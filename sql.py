import sqlite3
from datetime import datetime
from backup_account import create_station_accounts

db = "railsahay.db"


def login_check(username, password, table):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    query = f"""
        SELECT id, email, password
        FROM {table}
        WHERE email = ? AND password = ?
    """

    cur.execute(query, (username, password))

    row = cur.fetchone()

    conn.close()

    return dict(row) if row else None


def register_user(name, email, mobno, password):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO user(name, email, mobile, password)
        VALUES (?, ?, ?, ?)
        """,
        (name, email, mobno, password)
    )

    conn.commit()
    conn.close()


def sql():
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("SELECT * FROM user")
    users = [dict(row) for row in cur.fetchall()]

    cur.execute("SELECT * FROM officer")
    officers = [dict(row) for row in cur.fetchall()]

    cur.execute("SELECT * FROM admin")
    admins = [dict(row) for row in cur.fetchall()]

    cur.execute("SELECT * FROM reports")
    reports = [dict(row) for row in cur.fetchall()]
    cur.execute("SELECT * FROM selenium_log")
    selenium_logs = [dict(row) for row in cur.fetchall()]
    conn.close()

    return users, officers, admins, reports, selenium_logs

def check_mail(mail):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    cur.execute(
        "SELECT email FROM user WHERE email = ?",
        (mail,)
    )

    status = cur.fetchall()

    conn.close()

    return status


def change_password(new_password, email, table):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    query = f"""
        UPDATE {table}
        SET password = ?
        WHERE email = ?
    """

    cur.execute(query, (new_password, email))

    conn.commit()
    conn.close()

    return True


def update(id):
    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT status FROM officer WHERE id = ?",
        (id,)
    )

    result = cursor.fetchone()

    if result is None:
        conn.close()
        return None

    current_status = result[0]

    if current_status == "Active":
        new_status = "Inactive"
    else:
        new_status = "Active"

    cursor.execute(
        "UPDATE officer SET status = ? WHERE id = ?",
        (new_status, id)
    )

    conn.commit()
    conn.close()

    return new_status


def assign_officer(station):

    if not station:
        return None

    station = station.strip()

    if not station:
        return None

    conn = sqlite3.connect(db)
    cur = conn.cursor()


  
    cur.execute(
        """
        SELECT id
        FROM admin
        WHERE LOWER(TRIM(station)) = LOWER(TRIM(?))
        LIMIT 1
        """,
        (station,)
    )

    admin = cur.fetchone()




    if admin is None:

        conn.close()

        backup = create_station_accounts(station)

        if not backup:
            return None

        return backup["officer_id"]



    cur.execute(
        """
        SELECT o.id

        FROM officer o

        LEFT JOIN reports r
            ON o.id = r.officer_id
            AND (
                r.closed_date IS NULL
                OR r.closed_date = ''
            )

        WHERE LOWER(TRIM(o.station)) = LOWER(TRIM(?))
        AND o.status = 'Active'

        GROUP BY o.id

        ORDER BY COUNT(r.id)

        LIMIT 1
        """,
        (station,)
    )

    officer = cur.fetchone()

    conn.close()



    if officer:
        return officer[0]


    return None

def report_submit(
    user_id,
    object_name,
    description,
    train_no,
    train_start_date,
    coach_seat,
    officer_id,
    station
):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    submission_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    query = """
        INSERT INTO reports (
            user_id,
            object,
            description,
            train_number,
            train_start_date,
            coach_seat,
            officer_id,
            station,
            submission_date,
            closed_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    cur.execute(query, (
        user_id,
        object_name,
        description,
        train_no,
        train_start_date,
        coach_seat,
        officer_id,
        station,
        submission_date,
        None
    ))

    conn.commit()

    report_id = cur.lastrowid

    conn.close()

    return report_id
def create_selenium_log(
    report_id,
    train_number,
    train_start_date
):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO selenium_log (
            report_id,
            train_number,
            train_start_date,
            next_station,
            status,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            report_id,
            train_number,
            train_start_date,
            None,
            "processing",
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
    )

    conn.commit()

    log_id = cur.lastrowid

    conn.close()

    return log_id
def update_selenium_log(
    report_id,
    status,
    next_station=None
):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE selenium_log
        SET
            status = ?,
            next_station = ?
        WHERE report_id = ?
        """,
        (
            status,
            next_station,
            report_id
        )
    )

    conn.commit()
    conn.close()
def get_selenium_log(report_id):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()

    cur.execute(
        """
        SELECT *
        FROM selenium_log
        WHERE report_id = ?
        ORDER BY id DESC
        LIMIT 1
        """,
        (report_id,)
    )

    row = cur.fetchone()

    conn.close()

    return dict(row) if row else None
def update_report_station(
    report_id,
    station,
    officer_id
):
    conn = sqlite3.connect(db)
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE reports
        SET
            station = ?,
            officer_id = ?
        WHERE id = ?
        """,
        (
            station,
            officer_id,
            report_id
        )
    )

    conn.commit()
    conn.close()

def get_reports(station, assigned=True):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    if assigned:
        cursor.execute("""
            SELECT
                r.*,
                u.name AS user_name,
                u.mobile AS user_mobile,
                o.name AS officer_name
            FROM reports r
            LEFT JOIN user u
                ON r.user_id = u.id
            LEFT JOIN officer o
                ON r.officer_id = o.id
            WHERE r.station = ?
              AND r.officer_id IS NOT NULL
            ORDER BY r.id DESC
        """, (station,))

    else:
        cursor.execute("""
            SELECT
                r.*,
                u.name AS user_name,
                u.mobile AS user_mobile,
                o.name AS officer_name
            FROM reports r
            LEFT JOIN user u
                ON r.user_id = u.id
            LEFT JOIN officer o
                ON r.officer_id = o.id
            WHERE r.station = ?
              AND r.officer_id IS NULL
            ORDER BY r.id DESC
        """, (station,))

    reports = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return reports


def read(id):
    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT status FROM officer WHERE id = ?",
        (id,)
    )

    officer = cursor.fetchone()

    conn.close()

    return officer[0] if officer else None


def get_reports(station, assigned=True):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    if assigned:
        cursor.execute("""
            SELECT
                r.*,
                u.name AS user_name,
                u.mobile AS user_mobile,
                o.name AS officer_name
            FROM reports r
            LEFT JOIN user u
                ON r.user_id = u.id
            LEFT JOIN officer o
                ON r.officer_id = o.id
            WHERE r.station = ?
              AND r.officer_id IS NOT NULL
            ORDER BY r.id DESC
        """, (station,))

    else:
        cursor.execute("""
            SELECT
                r.*,
                u.name AS user_name,
                u.mobile AS user_mobile,
                o.name AS officer_name
            FROM reports r
            LEFT JOIN user u
                ON r.user_id = u.id
            LEFT JOIN officer o
                ON r.officer_id = o.id
            WHERE r.station = ?
              AND r.officer_id IS NULL
            ORDER BY r.id DESC
        """, (station,))

    reports = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return reports
def get_data(table, id):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    query = f"SELECT * FROM {table} WHERE id = ?"
    cur.execute(query, (id,))

    row = cur.fetchone()
    data = dict(row) if row else None

    conn.close()

    return data
def get_admin_dashboard(station):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # -----------------------------------------
    # TOTAL REPORTS TODAY
    # -----------------------------------------

    cur.execute("""
        SELECT COUNT(*)
        FROM reports
        WHERE LOWER(station) = LOWER(?)
        AND date(submission_date) = date('now', 'localtime')
    """, (station,))

    total_reports = cur.fetchone()[0]


    # -----------------------------------------
    # TOTAL REPORTING OFFICERS TODAY
    # Officers who had at least one report
    # assigned to them today
    # -----------------------------------------

    cur.execute("""
        SELECT COUNT(DISTINCT officer_id)
        FROM reports
        WHERE LOWER(station) = LOWER(?)
        AND officer_id IS NOT NULL
        AND date(submission_date) = date('now', 'localtime')
    """, (station,))

    reporting_officers = cur.fetchone()[0]


    # -----------------------------------------
    # TOTAL BUSY OFFICERS
    # Officers having at least one
    # open report
    # -----------------------------------------

    cur.execute("""
        SELECT COUNT(DISTINCT r.officer_id)
        FROM reports r
        JOIN officer o
            ON r.officer_id = o.id
        WHERE LOWER(r.station) = LOWER(?)
        AND r.officer_id IS NOT NULL
        AND r.closed_date IS NULL
        AND LOWER(o.station) = LOWER(?)
    """, (station, station))

    busy_officers = cur.fetchone()[0]


    # -----------------------------------------
    # RESOLVED CASES TODAY
    # -----------------------------------------

    cur.execute("""
        SELECT COUNT(*)
        FROM reports
        WHERE LOWER(station) = LOWER(?)
        AND closed_date IS NOT NULL
        AND date(closed_date) = date('now', 'localtime')
    """, (station,))

    resolved_cases = cur.fetchone()[0]


    # -----------------------------------------
    # PENDING CASES TODAY
    # Reports submitted today which are
    # still open
    # -----------------------------------------

    cur.execute("""
        SELECT COUNT(*)
        FROM reports
        WHERE LOWER(station) = LOWER(?)
        AND closed_date IS NULL
        AND date(submission_date) = date('now', 'localtime')
    """, (station,))

    pending_cases = cur.fetchone()[0]


    # -----------------------------------------
    # OFFICER DATA
    #
    # One row per officer.
    #
    # If an officer has an open report,
    # retrieve the latest open report.
    # -----------------------------------------

    cur.execute("""
        SELECT
            o.id,
            o.name,
            o.mobile,
            o.status,
            o.station,

            (
                SELECT r.id
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS report_id,

            (
                SELECT r.train_number
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS train_number,

            (
                SELECT r.object
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS object,

            (
                SELECT r.description
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS description,

            (
                SELECT r.coach_seat
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS coach_seat,

            (
                SELECT r.submission_date
                FROM reports r
                WHERE r.officer_id = o.id
                AND r.closed_date IS NULL
                ORDER BY r.id DESC
                LIMIT 1
            ) AS submission_date

        FROM officer o

        WHERE LOWER(o.station) = LOWER(?)

        ORDER BY o.id
    """, (station,))

    rows = cur.fetchall()


    # -----------------------------------------
    # BUILD OFFICER LIST
    # -----------------------------------------

    officers = []

    for row in rows:

        officer = {
            "id": row["id"],
            "name": row["name"],
            "mobile": row["mobile"],
            "status": row["status"],
            "station": row["station"],

            "report_id": row["report_id"],
            "train_number": row["train_number"],
            "object": row["object"],
            "description": row["description"],
            "coach_seat": row["coach_seat"],
            "submission_date": row["submission_date"]
        }

        officers.append(officer)


    # -----------------------------------------
    # CLOSE DATABASE
    # -----------------------------------------

    conn.close()


    # -----------------------------------------
    # RETURN DASHBOARD DATA
    # -----------------------------------------

    return {
        "total_reports": total_reports,
        "reporting_officers": reporting_officers,
        "busy_officers": busy_officers,
        "resolved_cases": resolved_cases,
        "pending_cases": pending_cases,
        "officers": officers
    }
def get_officer_reports(officer_id):
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    cur.execute("""
        SELECT *
        FROM reports
        WHERE officer_id = ?
          AND closed_date IS NULL
        ORDER BY id DESC
    """, (officer_id,))

    reports = [dict(row) for row in cur.fetchall()]

    conn.close()

    return reports
