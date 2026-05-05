from app import create_app
from app.extensions import db
from app.models import User
from werkzeug.security import generate_password_hash


app = create_app()


def create_doctor(email, password, name="Doctor"):

    with app.app_context():

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            print("User already exists.")
            return

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role="doctor"
        )

        db.session.add(user)
        db.session.commit()

        print("Doctor user created successfully!")


if __name__ == "__main__":
    create_doctor("himani@synara.com", "123456")