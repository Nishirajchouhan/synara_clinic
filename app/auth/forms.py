from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length


# ================= LOGIN FORM =================
class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "Enter Email"}
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired()],
        render_kw={"placeholder": "Enter Password"}
    )

    submit = SubmitField("Login")


# ================= ADD USER FORM =================
class AddUserForm(FlaskForm):

    name = StringField(
        "Name",
        validators=[DataRequired(), Length(min=2, max=120)],
        render_kw={"placeholder": "Enter Username"}
    )

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()],
        render_kw={"placeholder": "Enter Email"}
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6)],
        render_kw={"placeholder": "Enter Password"}
    )

    role = SelectField(
        "Role",
        choices=[
            ("doctor", "Doctor"),
            ("receptionist", "Receptionist")
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField("Create User")