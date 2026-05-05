from flask import render_template, redirect, url_for, flash, request
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)
from werkzeug.security import check_password_hash, generate_password_hash
from urllib.parse import urlparse, urljoin

from app.models import User
from app.extensions import db
from .forms import LoginForm, AddUserForm
from . import auth


# ================= SAFE REDIRECT HELPER =================
def is_safe_url(target):
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, target))
    return test_url.scheme in ("http", "https") and ref_url.netloc == test_url.netloc


# ================= LOGIN =================
@auth.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password_hash, form.password.data):
            login_user(user)

            next_page = request.args.get("next")
            if next_page and is_safe_url(next_page):
                return redirect(next_page)

            return redirect(url_for("main.home"))

        flash("Invalid email or password", "danger")

    return render_template("login.html", form=form)


# ================= LOGOUT =================
@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully", "info")
    return redirect(url_for("auth.login"))


# ================= ADD USER =================
@auth.route("/add-user", methods=["GET", "POST"])
@login_required
def add_user():

    if current_user.role != "doctor":
        flash("Access denied", "danger")
        return redirect(url_for("main.home"))

    form = AddUserForm()

    if form.validate_on_submit():

        # Prevent duplicate emails
        existing_user = User.query.filter_by(email=form.email.data).first()
        if existing_user:
            flash("Email already exists", "danger")
            return redirect(request.url)

        user = User(
            name=form.name.data,
            email=form.email.data,
            password_hash=generate_password_hash(form.password.data),
            role=form.role.data
        )

        db.session.add(user)
        db.session.commit()

        flash("User created successfully!", "success")
        return redirect(url_for("auth.add_user"))

    return render_template("add_user.html", form=form)