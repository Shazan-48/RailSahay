from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    jsonify,
    url_for
)

import sqlite3

from sql import (
    sql,
    update,
    assign_officer,
    report_submit,
    get_data,
    create_selenium_log,
    update_selenium_log,
    update_report_station,
    get_officer_reports
)

from routes.account import account
from routes.admin import admin

from response import (
    not_allowed,
    access_denied
)

from no_html_train_tracker2 import get_next_station
from mail import send_found_object_email,send_not_found_email



app = Flask(__name__)

app.secret_key = "hello"


app.register_blueprint(account)

app.register_blueprint(
    admin,
    url_prefix="/admin"
)


# ==========================================================
# LANDING
# ==========================================================

@app.route("/")
def landing():

    return render_template(
        "landing.html"
    )


# ==========================================================
# ALLOWED ROLES
# ==========================================================

allowed = [
    "admin",
    "user",
    "officer"
]


# ==========================================================
# HOME
# ==========================================================

@app.route("/home/<role>")
def home(role):

    if role not in allowed:
        return not_allowed()

    if "username" not in session:

        return redirect(
            url_for(
                "account.login",
                role=role
            )
        )

    if session.get("role") != role:
        return access_denied()

    path = f"/{role}/home.html"

    data = get_data(
        role,
        session["id"]
    )

    return render_template(
        path,
        data=data
    )



@app.route(
    "/submit-report",
    methods=["POST"]
)
def submit_report():

    if "username" not in session:
        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401

    if session.get("role") != "user":
        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403

    data = request.get_json()

    if not data:

        return jsonify({
            "success": False,
            "message": "No data received"
        }), 400


    # ------------------------------------------------------
    # GET FORM DATA
    # ------------------------------------------------------

    train_no = data.get(
        "train_no"
    )

    train_start_date = data.get(
        "train_start_date"
    )

    coach_seat = data.get(
        "coach_seat"
    )

    object_name = data.get(
        "object"
    )

    description = data.get(
        "description"
    )

    user_id = session["id"]


    print(
        "Received report:"
    )

    print(
        "Train No:",
        train_no
    )

    print(
        "Date:",
        train_start_date
    )

    print(
        "Coach/Seat:",
        coach_seat
    )

    print(
        "Object:",
        object_name
    )

    print(
        "Description:",
        description
    )


    # ------------------------------------------------------
    # CREATE REPORT
    #
    # Station = None
    # Officer = None
    #
    # They will be determined later.
    # ------------------------------------------------------

    report_id = report_submit(
        user_id,
        object_name,
        description,
        train_no,
        train_start_date,
        coach_seat,
        None,
        None
    )


    # ------------------------------------------------------
    # CREATE SELENIUM LOG
    # ------------------------------------------------------

    create_selenium_log(
        report_id,
        train_no,
        train_start_date
    )


    # ------------------------------------------------------
    # SAVE REPORT ID IN SESSION
    # ------------------------------------------------------

    session["report_id"] = report_id


    print(
        "Report created:",
        report_id
    )


    # ------------------------------------------------------
    # DO NOT RUN SELENIUM HERE
    #
    # Return immediately so browser can display loading.html.
    # ------------------------------------------------------

    return jsonify({
        "success": True,
        "report_id": report_id,
        "message": "Report created successfully"
    }), 200


# ==========================================================
# LOADING PAGE
# ==========================================================

@app.route("/loading")
def loading():

    if "username" not in session:
        return access_denied()

    if session.get("role") != "user":
        return access_denied()


    report_id = request.args.get(
        "report_id",
        type=int
    )


    if not report_id:

        return (
            "Invalid report ID",
            400
        )


    return render_template(
        "loading.html",
        report_id=report_id
    )


# ==========================================================
# PROCESS REPORT
#
# Selenium runs HERE.
#
# loading.html calls this route.
# ==========================================================

@app.route(
    "/process-report",
    methods=["POST"]
)
def process_report():

    if "username" not in session:

        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401


    if session.get("role") != "user":

        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403


    data = request.get_json()


    if not data:

        return jsonify({
            "success": False,
            "message": "No data received"
        }), 400


    report_id = data.get(
        "report_id"
    )


    if not report_id:

        return jsonify({
            "success": False,
            "message": "Report ID missing"
        }), 400


    # ------------------------------------------------------
    # GET REPORT
    # ------------------------------------------------------

    conn = sqlite3.connect(
        "railsahay.db"
    )

    conn.row_factory = sqlite3.Row

    cur = conn.cursor()


    cur.execute(
        """
        SELECT
            train_number,
            train_start_date
        FROM reports
        WHERE id = ?
        """,
        (report_id,)
    )


    report = cur.fetchone()

    conn.close()


    if not report:

        return jsonify({
            "success": False,
            "message": "Report not found"
        }), 404


    train_no = report[
        "train_number"
    ]

    train_start_date = report[
        "train_start_date"
    ]


    # ------------------------------------------------------
    # RUN SELENIUM / TRAIN TRACKER
    # ------------------------------------------------------

    try:

        print(
            "Starting train tracking for:",
            train_no,
            train_start_date
        )


        station = get_next_station(
            train_no,
            train_start_date
        )


        # ==================================================
        # SELENIUM FAILED
        # ==================================================

        if not station:

            print(
                "Next station not found."
            )


            update_selenium_log(
                report_id,
                "failed",
                None
            )


            return jsonify({
                "success": True,
                "status": "failed",
                "message":
                    "Next station could not be found"
            })


        # ==================================================
        # SELENIUM SUCCESS
        # ==================================================

        station = station.strip()


        print(
            "Next station:",
            station
        )


        update_selenium_log(
            report_id,
            "success",
            station
        )


        # --------------------------------------------------
        # FIND AVAILABLE OFFICER
        # --------------------------------------------------

        officer_id = assign_officer(
            station
        )


        print(
            "Assigned officer:",
            officer_id
        )


        # --------------------------------------------------
        # SAVE STATION + OFFICER
        # --------------------------------------------------

        update_report_station(
            report_id,
            station,
            officer_id
        )


        return jsonify({

            "success": True,

            "status": "success",

            "station": station,

            "officer_id": officer_id

        })


    except Exception as e:

        print(
            "Selenium/process error:",
            e
        )


        update_selenium_log(
            report_id,
            "failed",
            None
        )


        return jsonify({

            "success": True,

            "status": "failed",

            "message":
                "Unable to determine next station"

        })


# ==========================================================
# MANUAL STATION
#
# Used when Selenium fails.
# ==========================================================

@app.route(
    "/manual-station",
    methods=["POST"]
)
def manual_station():

    if "username" not in session:

        return jsonify({
            "success": False,
            "message": "Not logged in"
        }), 401


    if session.get("role") != "user":

        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403


    data = request.get_json()


    if not data:

        return jsonify({
            "success": False,
            "message": "No data received"
        }), 400


    report_id = data.get(
        "report_id"
    )

    station = data.get(
        "station"
    )


    if not report_id:

        return jsonify({
            "success": False,
            "message": "Report ID missing"
        }), 400


    if not station:

        return jsonify({
            "success": False,
            "message": "Station missing"
        }), 400


    station = station.strip()


    if not station:

        return jsonify({
            "success": False,
            "message": "Station cannot be empty"
        }), 400


    print(
        "Manual station entered:",
        station
    )


    # ------------------------------------------------------
    # FIND OFFICER
    # ------------------------------------------------------

    officer_id = assign_officer(
        station
    )


    print(
        "Manual station officer:",
        officer_id
    )


    # ------------------------------------------------------
    # SAVE STATION + OFFICER
    #
    # IMPORTANT:
    #
    # Even if officer_id is None,
    # station is still saved.
    # ------------------------------------------------------

    update_report_station(
        report_id,
        station,
        officer_id
    )


    # ------------------------------------------------------
    # UPDATE SELENIUM LOG
    # ------------------------------------------------------

    update_selenium_log(
        report_id,
        "manual",
        station
    )


    return jsonify({

        "success": True,

        "station": station,

        "officer_id": officer_id,

        "message":
            "Station saved successfully"

    })


# ==========================================================
# FOUND OBJECT
# ==========================================================

@app.route("/found")
def found():

    report_id = request.args.get(
        "data",
        type=int
    )


    if not report_id:

        return (
            "Invalid report ID",
            400
        )


    conn = sqlite3.connect(
        "railsahay.db"
    )

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()


    try:

        cursor.execute(
            """
            SELECT
                id,
                user_id,
                object,
                station,
                closed_date
            FROM reports
            WHERE id = ?
            """,
            (report_id,)
        )


        report = cursor.fetchone()


        if not report:

            return (
                "Report not found",
                404
            )


        if report["closed_date"]:

            return (
                "Report is already closed",
                400
            )


        cursor.execute(
            """
            SELECT
                id,
                name,
                email
            FROM user
            WHERE id = ?
            """,
            (report["user_id"],)
        )


        user = cursor.fetchone()


        if not user:

            return (
                "User not found",
                404
            )


        if not user["email"]:

            return (
                "User does not have an email address",
                400
            )


        email_sent = send_found_object_email(

            receiver_email=user["email"],

            user_name=user["name"],

            object_name=report["object"],

            station_name=report["station"]

        )


        if email_sent:

            print(
                f"MAIL SENT TO: {user['email']}"
            )

        else:

            print(
                f"MAIL NOT SENT TO: {user['email']}"
            )

            return (
                "Email could not be sent. "
                "Report was not closed."
            ), 500


        cursor.execute(
            """
            UPDATE reports
            SET closed_date = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (report_id,)
        )


        conn.commit()


        return redirect(
            "/admin/reports?status=assigned"
        )


    except sqlite3.Error as e:

        conn.rollback()


        print(
            "Database error:",
            e
        )


        return (
            "Database error",
            500
        )


    finally:

        conn.close()
@app.route("/not-found")
def not_found():

    report_id = request.args.get(
        "data",
        type=int
    )

    if not report_id:

        return (
            "Invalid report ID",
            400
        )


    conn = sqlite3.connect(
        "railsahay.db"
    )

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()


    try:

        # --------------------------------------------------
        # GET REPORT
        # --------------------------------------------------

        cursor.execute(
            """
            SELECT
                id,
                user_id,
                object,
                closed_date
            FROM reports
            WHERE id = ?
            """,
            (report_id,)
        )

        report = cursor.fetchone()


        if not report:

            return (
                "Report not found",
                404
            )


        # --------------------------------------------------
        # CHECK IF ALREADY CLOSED
        # --------------------------------------------------

        if report["closed_date"]:

            return (
                "Report is already closed",
                400
            )


        # --------------------------------------------------
        # GET USER
        # --------------------------------------------------

        cursor.execute(
            """
            SELECT
                id,
                name,
                email
            FROM user
            WHERE id = ?
            """,
            (report["user_id"],)
        )

        user = cursor.fetchone()


        if not user:

            return (
                "User not found",
                404
            )


        # --------------------------------------------------
        # CHECK EMAIL
        # --------------------------------------------------

        if not user["email"]:

            return (
                "User does not have an email address",
                400
            )


        # --------------------------------------------------
        # SEND NOT FOUND EMAIL
        # --------------------------------------------------

        email_sent = send_not_found_email(

            receiver_email=user["email"],

            user_name=user["name"],

            object_name=report["object"]

        )


        # --------------------------------------------------
        # EMAIL FAILED
        # --------------------------------------------------

        if not email_sent:

            print(
                f"MAIL NOT SENT TO: {user['email']}"
            )

            return (
                "Email could not be sent. "
                "Report was not closed."
            ), 500


        # --------------------------------------------------
        # EMAIL SUCCESSFUL
        # --------------------------------------------------

        print(
            f"NOT-FOUND MAIL SENT TO: {user['email']}"
        )


        # --------------------------------------------------
        # CLOSE REPORT
        # --------------------------------------------------

        cursor.execute(
            """
            UPDATE reports
            SET closed_date = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (report_id,)
        )


        conn.commit()


        # --------------------------------------------------
        # RETURN TO ASSIGNED REPORTS
        # --------------------------------------------------

        return redirect(
            "/admin/reports?status=assigned"
        )


    except sqlite3.Error as e:

        conn.rollback()

        print(
            "Database error:",
            e
        )

        return (
            "Database error",
            500
        )


    finally:

        conn.close()


# ==========================================================
# DATABASE VIEW
# ==========================================================

@app.route("/db")
def database():

    (
        users,
        officers,
        admins,
        reports,
        selenium_logs
    ) = sql()


    return render_template(
        "sql.html",
        users=users,
        officers=officers,
        admins=admins,
        reports=reports,
        selenium_logs=selenium_logs
    )


# ==========================================================
# OFFICER STATUS
# ==========================================================

@app.route(
    "/officer/status",
    methods=["POST"]
)
def officer_status():

    if "username" not in session:

        return redirect(
            url_for(
                "account.login",
                role="officer"
            )
        )


    if session.get("role") != "officer":

        return access_denied()


    update(
        session["id"]
    )


    return redirect(
        url_for(
            "home",
            role="officer"
        )
    )
@app.route("/officer/reports")
def officer_reports():
    data = get_officer_reports(session.get("id"))
    print(data)
    return render_template("/officer/reports.html",reports=data)

# ==========================================================
# RUN
# ==========================================================

if __name__ == "__main__":

    app.run(
        debug=False,
        host="0.0.0.0"
    )