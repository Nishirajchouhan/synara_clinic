from app.extensions import db
from app.models import Patient


def generate_patient_id():
    """
    Generates sequential Patient ID like:
    SYN-P0001
    SYN-P0002
    """

    last_patient = (
        db.session.query(Patient)
        .order_by(Patient.id.desc())
        .first()
    )

    if not last_patient:
        return "SYN-P0001"

    try:
        last_number = int(last_patient.patient_id.replace("SYN-P", ""))
    except (ValueError, AttributeError):
        last_number = 0

    new_number = last_number + 1

    return f"SYN-P{new_number:04d}"