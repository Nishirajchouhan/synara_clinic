from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime, timedelta

from sqlalchemy.exc import IntegrityError

from . import main
from app.extensions import db
from app.models import (
    Patient, Bill, BillItem, Medicine,
    Treatment, Appointment, Visit, User
)
from app.utils import generate_patient_id
from .forms import AddPatientForm, AppointmentForm


# ================= AUTO UPDATE =================
def auto_update_appointments():
    now = datetime.utcnow()
    scheduled = Appointment.query.filter_by(status="scheduled").all()
    for appt in scheduled:
        try:
            if appt.appointment_date and appt.appointment_time:
                appt_dt = datetime.combine(appt.appointment_date, appt.appointment_time)
                if now > appt_dt + timedelta(minutes=30):
                    appt.status = "missed"
        except Exception:
            pass
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()


# ================= DASHBOARD =================
@main.route("/")
@login_required
def home():
    auto_update_appointments()
    
    time_filter = request.args.get("time_filter", "today")
    specific_date_str = request.args.get("specific_date", "")
    
    now = datetime.utcnow()
    # default to today
    start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    if specific_date_str:
        try:
            parsed_date = datetime.strptime(specific_date_str, "%Y-%m-%d")
            start_date = parsed_date
            end_date = parsed_date.replace(hour=23, minute=59, second=59, microsecond=999999)
            time_filter = "custom"
        except ValueError:
            pass
    else:
        if time_filter == "this_week":
            start_date = now - timedelta(days=now.weekday())
            start_date = start_date.replace(hour=0, minute=0, second=0, microsecond=0)
        elif time_filter == "this_month":
            start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        elif time_filter == "this_year":
            start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        elif time_filter == "all_time":
            start_date = datetime(2000, 1, 1)

    # Filtered Queries
    total_patients = Patient.query.filter_by(is_active=True).count() # Global fixed
    
    bills_query = Bill.query.filter(Bill.created_at >= start_date, Bill.created_at <= end_date).all()
    filtered_revenue = sum(b.total_amount for b in bills_query)
    filtered_bills_count = len(bills_query)
    
    filtered_appointments_count = Appointment.query.filter(Appointment.appointment_date >= start_date.date(), Appointment.appointment_date <= end_date.date()).count()

    # Upcoming Appointments Widget
    upcoming_appointments = Appointment.query.filter(
        Appointment.appointment_date >= now.date(), 
        Appointment.status == "scheduled"
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(5).all()

    # Recent Patients Widget
    recent_patients = Patient.query.filter_by(is_active=True).order_by(Patient.id.desc()).limit(5).all()
    
    # Low Stock Alert
    low_stock_medicines = Medicine.query.filter(Medicine.stock < 5).all()
    
    return render_template(
        "home.html", 
        total_patients=total_patients,
        filtered_revenue=filtered_revenue,
        filtered_bills_count=filtered_bills_count,
        filtered_appointments_count=filtered_appointments_count,
        time_filter=time_filter,
        specific_date=specific_date_str,
        upcoming_appointments=upcoming_appointments,
        recent_patients=recent_patients,
        low_stock_medicines=low_stock_medicines
    )


# ================= ADD PATIENT =================
@main.route("/add-patient", methods=["GET", "POST"])
@login_required
def add_patient():
    form = AddPatientForm()
    if form.validate_on_submit():
        existing = Patient.query.filter_by(mobile=form.mobile.data).first()
        if existing:
            flash("Patient already exists", "danger")
            return redirect(request.url)
        try:
            patient = Patient(
                patient_id=generate_patient_id(),
                name=form.name.data,
                age=form.age.data,
                gender=form.gender.data,
                mobile=form.mobile.data,
                address=form.address.data,
                concern=form.concern.data,
                is_active=True
            )
            db.session.add(patient)
            db.session.commit()
            flash("Patient added successfully", "success")
            return redirect(url_for("main.patient_profile", id=patient.id))
        except IntegrityError:
            db.session.rollback()
            flash("Database error occurred while adding the patient.", "danger")
    return render_template("add_patient.html", form=form)


# ================= DELETE PATIENT =================
@main.route("/delete-patient/<int:id>")
@login_required
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    try:
        patient.is_active = False # Soft delete
        db.session.commit()
        flash("Patient deleted.", "success")
    except Exception:
        db.session.rollback()
        flash("Error deleting patient.", "danger")
    return redirect(url_for("main.patients"))


# ================= PATIENTS =================
@main.route("/patients")
@login_required
def patients():
    search = request.args.get("search", "")
    query = Patient.query.filter_by(is_active=True)
    if search:
        query = query.filter(Patient.name.ilike(f"%{search}%"))
    patients = query.order_by(Patient.id.desc()).all()
    return render_template("patients.html", patients=patients, search=search)


# ================= PATIENT PROFILE =================
@main.route("/patient/<int:id>")
@login_required
def patient_profile(id):
    patient = Patient.query.get_or_404(id)
    visits = Visit.query.filter_by(patient_id=id).order_by(Visit.created_at.desc()).all()
    total_revenue = sum(v.bill.total_amount for v in visits if v.bill)
    return render_template(
        "patient_profile.html", 
        patient=patient, 
        visits=visits, 
        total_revenue=total_revenue
    )


# ================= BOOK APPOINTMENT =================
@main.route("/book-appointment/<int:patient_id>", methods=["GET", "POST"])
@login_required
def book_appointment(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    form = AppointmentForm()
    
    # Populate doctors
    doctors = User.query.filter_by(role="doctor").all()
    form.doctor.choices = [(d.id, d.name) for d in doctors]
    
    if form.validate_on_submit():
        try:
            appt = Appointment(
                patient_id=patient.id,
                doctor_id=form.doctor.data,
                appointment_date=form.appointment_date.data,
                appointment_time=form.appointment_time.data,
                status="scheduled",
                notes=form.notes.data
            )
            db.session.add(appt)
            db.session.commit()
            flash("Appointment booked successfully.", "success")
            return redirect(url_for("main.patient_profile", id=patient.id))
        except IntegrityError:
            db.session.rollback()
            flash("Database error. Could not book appointment.", "danger")
            
    return render_template("book_appointment.html", form=form, patient=patient)


# ================= START VISIT =================
@main.route("/start-visit/<int:patient_id>")
@login_required
def start_visit(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    try:
        visit = Visit(patient_id=patient.id, doctor_id=current_user.id)
        db.session.add(visit)
        db.session.commit()
        return redirect(url_for("main.visit_billing", visit_id=visit.id))
    except Exception:
        db.session.rollback()
        flash("Error starting visit.", "danger")
        return redirect(url_for("main.patient_profile", id=patient.id))


# ================= VISIT BILLING =================
@main.route("/visit/<int:visit_id>/billing", methods=["GET", "POST"])
@login_required
def visit_billing(visit_id):
    visit = Visit.query.get_or_404(visit_id)
    medicines = Medicine.query.all()

    if request.method == "POST":
        try:
            bill = Bill(bill_number=f"SYN-{Bill.query.count()+1:04}", visit_id=visit.id)
            db.session.add(bill)
            db.session.flush()

            total = 300  # consultation
            db.session.add(BillItem(
                bill_id=bill.id, 
                item_type="consultation", 
                item_name="Consultation", 
                quantity=1, 
                price=300
            ))

            medicine_ids = request.form.getlist("medicine_id")
            quantities = request.form.getlist("quantity")

            for mid, qty in zip(medicine_ids, quantities):
                if not mid or not qty: continue
                try:
                    qty = int(qty)
                except ValueError:
                    continue

                med = Medicine.query.get(int(mid))
                if not med: continue
                
                if med.stock < qty:
                    flash(f"Out of stock: {med.name}", "danger")
                    db.session.rollback()
                    return redirect(request.url)

                med.stock -= qty
                db.session.add(BillItem(
                    bill_id=bill.id, 
                    item_type="medicine", 
                    item_name=med.name, 
                    quantity=qty, 
                    price=med.price
                ))
                total += med.price * qty

            bill.total_amount = total
            bill.payment_mode = request.form.get("payment_mode", "cash")
            db.session.commit()
            return redirect(url_for("main.bill_receipt", bill_id=bill.id))
            
        except IntegrityError:
            db.session.rollback()
            flash("Database error saving bill.", "danger")

    return render_template("visit_billing.html", visit=visit, medicines=medicines)


# ================= BILL RECEIPT =================
@main.route("/bill/<int:bill_id>")
@login_required
def bill_receipt(bill_id):
    bill = Bill.query.get_or_404(bill_id)
    return render_template("bill_receipt.html", bill=bill)


# ================= INVENTORY =================
@main.route("/inventory")
@login_required
def inventory():
    medicines = Medicine.query.order_by(Medicine.name).all()
    return render_template("inventory.html", medicines=medicines)


# ================= ADD MEDICINE =================
@main.route("/add-medicine", methods=["GET", "POST"])
@login_required
def add_medicine():
    if request.method == "POST":
        try:
            price_str = request.form.get("price")
            stock_str = request.form.get("stock")
            name = request.form.get("name", "").strip()
            
            price = float(price_str) if price_str else 0.0
            stock = int(stock_str) if stock_str else 0
            
            if not name:
                flash("Medicine name is required", "danger")
                return redirect(request.url)
                
            medicine = Medicine(name=name, price=price, stock=stock)
            db.session.add(medicine)
            db.session.commit()
            return redirect(url_for("main.inventory"))
        except ValueError:
            flash("Invalid numbers submitted.", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Database error", "danger")
    return render_template("add_medicine.html")


# ================= EDIT MEDICINE =================
@main.route("/edit-medicine/<int:id>", methods=["GET", "POST"])
@login_required
def edit_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            price_str = request.form.get("price")
            price = float(price_str) if price_str else 0.0
            
            if not name:
                flash("Name is required", "danger")
                return redirect(request.url)
                
            medicine.name = name
            medicine.price = price
            db.session.commit()
            flash("Medicine updated.", "success")
            return redirect(url_for("main.inventory"))
        except ValueError:
            flash("Invalid price", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Database error", "danger")
    return render_template("edit_medicine.html", medicine=medicine)


# ================= RESTOCK =================
@main.route("/restock/<int:id>", methods=["GET", "POST"])
@login_required
def restock_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    if request.method == "POST":
        try:
            qty_str = request.form.get("quantity")
            qty = int(qty_str) if qty_str else 0
            medicine.stock += qty
            db.session.commit()
        except ValueError:
            flash("Invalid quantity", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Database error", "danger")
        return redirect(url_for("main.inventory"))
    return render_template("restock.html", medicine=medicine)


# ================= DELETE MEDICINE =================
@main.route("/delete-medicine/<int:id>")
@login_required
def delete_medicine(id):
    medicine = Medicine.query.get_or_404(id)
    try:
        db.session.delete(medicine)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Cannot delete medicine due to existing backend records. Consider renaming or reusing it.", "danger")
    return redirect(url_for("main.inventory"))


# ================= UPDATE STATUS =================
@main.route("/appointment/<int:id>/status/<string:status>")
@login_required
def appointment_status(id, status):
    appt = Appointment.query.get_or_404(id)
    if status in ["completed", "cancelled", "missed", "scheduled"]:
        try:
            appt.status = status
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
    return redirect(url_for("main.appointments"))


# ================= RESCHEDULE =================
@main.route("/appointment/<int:id>/reschedule", methods=["POST"])
@login_required
def reschedule_appointment(id):
    appt = Appointment.query.get_or_404(id)
    new_date = request.form.get("appointment_date")
    new_time = request.form.get("appointment_time")
    if new_date and new_time:
        try:
            appt.appointment_date = datetime.strptime(new_date, "%Y-%m-%d").date()
            appt.appointment_time = datetime.strptime(new_time, "%H:%M").time()
            appt.status = "scheduled"
            db.session.commit()
            flash("Appointment rescheduled successfully", "success")
        except ValueError:
            flash("Invalid date or time format", "danger")
        except IntegrityError:
            db.session.rollback()
            flash("Database error", "danger")
    return redirect(url_for("main.appointments"))


# ================= APPOINTMENTS =================
@main.route("/appointments")
@login_required
def appointments():
    auto_update_appointments()
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    return render_template("appointments.html", appointments=appointments)