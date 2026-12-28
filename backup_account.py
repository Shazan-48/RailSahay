import sqlite3
import re


DB = "railsahay.db"


def normalize_station(station):
    """
    Convert station name into a consistent email-safe format.

    Examples:
        Panvel       -> panvel
        New Delhi    -> new-delhi
        Mumbai CSMT -> mumbai-csmt
    """

    if not station:
        return None

    station = station.strip().lower()

    station = re.sub(
        r"[^a-z0-9]+",
        "-",
        station
    )

    station = station.strip("-")

    return station


def create_station_accounts(station):
    """
    Create demo admin and officer accounts for a NEW station.

    This function should only be called after confirming
    that the station does not already exist in the admin table.

    Returns:
        {
            "admin_id": ...,
            "officer_id": ...,
            "station": ...,
            "admin_email": ...,
            "officer_email": ...
        }
    """

    if not station:
        return None

    station = station.strip()

    if not station:
        return None

    station_key = normalize_station(station)

    if not station_key:
        return None

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    try:

        # ==================================================
        # CREATE ADMIN
        # ==================================================

        admin_email = f"{station_key}@gmail.com"
        admin_password = "123"

        cursor.execute(
            """
            INSERT INTO admin (
                email,
                password,
                station
            )
            VALUES (?, ?, ?)
            """,
            (
                admin_email,
                admin_password,
                station
            )
        )

        admin_id = cursor.lastrowid


        # ==================================================
        # CREATE DEMO OFFICER
        # ==================================================

        officer_name = "Manohar Pandey"
        officer_mobile = "9999999999"
        officer_email = f"manohar{station_key}@gmail.com"
        officer_password = "123"

        cursor.execute(
            """
            INSERT INTO officer (
                name,
                mobile,
                email,
                status,
                password,
                station
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                officer_name,
                officer_mobile,
                officer_email,
                "Active",
                officer_password,
                station
            )
        )

        officer_id = cursor.lastrowid


        # ==================================================
        # SAVE
        # ==================================================

        conn.commit()


        return {
            "admin_id": admin_id,
            "officer_id": officer_id,
            "station": station,
            "admin_email": admin_email,
            "officer_email": officer_email
        }


    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()