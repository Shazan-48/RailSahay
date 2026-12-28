from flask import (
    Blueprint,
    render_template,
    request,
    session,
    redirect,
    url_for
)

from sql import (
    login_check,
    register_user,
    check_mail,
    change_password,
    get_data
)

from mail import send_otp
from response import not_allowed

import random


account = Blueprint("account", __name__)

allowed = [
    "admin",
    "user",
    "officer"
]


@account.route("/login/<role>", methods=["GET", "POST"])
def login(role):

    if role not in allowed:
        return not_allowed()

    if request.method == "GET":

        path = f"/{role}/login.html"

        return render_template(path)

    username = request.form.get("username")
    password = request.form.get("password")

    status = login_check(
        username,
        password,
        role
    )

    if not status:
        return "login failed"

    session["username"] = username
    session["role"] = role
    session["id"] = status["id"]
    session['email'] = username

    data = get_data(
        role,
        session["id"]
    )
    if role == "user":
        session["name"] = data["name"]

    if role in ["admin", "officer"]:
        session["station"] = data["station"]


    return redirect(
        url_for("home", role=role)
    )


@account.route(
    "/register",
    methods=["GET", "POST"]
)
def register():

    if request.method == "GET":
        return render_template(
            "/user/register.html"
        )

    name = request.form.get("name")
    mobno = request.form.get("mobno")
    email = request.form.get("email")
    password = request.form.get("password")

    register_user(
        name,
        email,
        mobno,
        password
    )

    return redirect(
        url_for("account.login", role="user")
    )


@account.route(
    "/forgot/<role>",
    methods=["GET", "POST"]
)
def forgot(role):

    if role not in allowed:
        return not_allowed()

    path = f"/{role}/forgot.html"

    if request.method == "GET":
        return render_template(path)

    email = request.form.get("email")

    session["email"] = email

    status = check_mail(email)

    if status:

        otp = random.randint(
            100000,
            999999
        )

        session["otp"] = otp

        send_otp(
            email,
            otp
        )

        return render_template(
            path,
            status=True
        )

    return render_template(
        path,
        status=False
    )


@account.route(
    "/otp/<role>",
    methods=["GET", "POST"]
)
def check(role):

    if role not in allowed:
        return not_allowed()

    if request.method == "GET":
        return not_allowed()

    otp_user = request.form.get("otp")

    try:
        otp_user = int(otp_user)
    except (TypeError, ValueError):
        return "Incorrect OTP"

    if otp_user == session.get("otp"):

        session["otp_status"] = True

        session.pop(
            "otp",
            None
        )

        return redirect(
            url_for(
                "account.change",
                role=role
            )
        )

    return "Incorrect OTP"


@account.route(
    "/change_password/<role>",
    methods=["GET", "POST"]
)
def change(role):

    if role not in allowed:
        return not_allowed()

    if request.method == "GET":

        if not session.get("otp_status"):
            return "Access denied", 403

        return render_template(
            "/user/change_password.html"
        )

    new_password = request.form.get(
        "new_password"
    )

    status = change_password(
        new_password,
        session.get("email"),
        role
    )

    if status:

        session.pop(
            "otp_status",
            None
        )

        return "Password Changed Successfully!"

    return "Password change failed", 400


@account.route("/logout")
def logout():

    session.clear()

    return redirect("/")
