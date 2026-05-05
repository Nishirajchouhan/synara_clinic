from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    IntegerField,
    SelectField,
    SubmitField,
    DateField,
    TimeField,
    TextAreaField
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange,
    Regexp
)


# ================= ADD PATIENT FORM =================
class AddPatientForm(FlaskForm):

    name = StringField(
        "Name",
        validators=[DataRequired(), Length(min=2, max=100)],
        render_kw={"placeholder": "Enter Patient Name"}
    )

    age = IntegerField(
        "Age",
        validators=[DataRequired(), NumberRange(min=0, max=120)],
        render_kw={"placeholder": "Enter Age"}
    )

    gender = SelectField(
        "Gender",
        choices=[
            ("Male", "Male"),
            ("Female", "Female"),
            ("Other", "Other")
        ],
        validators=[DataRequired()]
    )

    mobile = StringField(
        "Mobile",
        validators=[
            DataRequired(),
            Regexp(r"^[0-9]{10}$", message="Enter valid 10-digit mobile number")
        ],
        render_kw={"placeholder": "Enter Mobile Number"}
    )

    address = StringField(
        "Address",
        validators=[Length(max=255)],
        render_kw={"placeholder": "Enter Address"}
    )

    concern = SelectField(
        "Concern",
        choices=[
            ("Skin", "Skin"),
            ("Hair", "Hair")
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField("Add Patient")


# ================= APPOINTMENT FORM =================
class AppointmentForm(FlaskForm):

    appointment_date = DateField(
        "Date",
        validators=[DataRequired()]
    )

    appointment_time = TimeField(
        "Time",
        validators=[DataRequired()]
    )

    doctor = SelectField(
        "Doctor",
        coerce=int
    )

    notes = TextAreaField("Notes")

    submit = SubmitField("Book Appointment")