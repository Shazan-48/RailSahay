from flask import Blueprint, render_template, session, request,redirect,url_for

from response import login_required, access_denied
from sql import get_reports, get_admin_dashboard

admin = Blueprint("admin", __name__)


@admin.before_request
def admin_required():

    if "username" not in session:
        return login_required()

    if session.get("role") != "admin":
        return access_denied()


@admin.route("/reports", methods=["GET"])
def reports():

    status = request.args.get("status", "assigned")

    if status not in ["assigned", "unassigned"]:
        status = "assigned"

    station = session.get("station")

    assigned = status == "assigned"

    data = get_reports(
        station,
        assigned
    )

    return render_template(
        "admin/reports.html",
        reports=data,
        status=status,
        station=station
    )
@admin.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect(
            url_for(
                "account.login",
                role="admin"
            )
        )

    if session.get("role") != "admin":
        return access_denied()

    station = session.get("station")

    data = get_admin_dashboard(station)

    return render_template(
        "/admin/dashboard.html",
        data=data,
        station=station
    )
@admin.route("/officers")
def officers():

    station = session.get("station")

    data = get_admin_dashboard(station)

    return render_template(
        "admin/officers.html",
        data=data,
        station=station
    )