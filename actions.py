# actions.py
import csv
import os
import re
from datetime import datetime

from mysql.connector import Error

from db_connection import get_db_connection


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def clean_plate_text(plate: str) -> str:
    """Remove all non-alphanumeric characters, lowercase, and truncate to 20 chars."""
    cleaned = re.sub(r'[^a-zA-Z0-9]', '', plate).lower()
    return cleaned[:20]  # DB column is VARCHAR(20)


def _get_conn_or_raise():
    """Return a live DB connection or raise a RuntimeError."""
    conn = get_db_connection()
    if conn is None:
        raise RuntimeError("Could not connect to the database. Check your .env credentials.")
    return conn


# ─────────────────────────────────────────────
# Customer / Vehicle lookups
# ─────────────────────────────────────────────

def add_customer(custname, vehicletype, regnumber):
    try:
        conn = _get_conn_or_raise()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO ParkingData (custname, vehicletype, parkstatus, regnumber) VALUES (%s, %s, %s, %s)",
            (custname, vehicletype, "OUT", regnumber)
        )
        conn.commit()
        return "✅ Customer added successfully."
    except (Error, RuntimeError) as e:
        return f"❌ Error: {e}"
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()


def find_customer_by_name(name):
    try:
        conn = _get_conn_or_raise()
        cursor = conn.cursor(buffered=True)
        cursor.execute("SELECT * FROM ParkingData WHERE custname = %s", (name,))
        data = cursor.fetchone()
        return data  # tuple or None
    except (Error, RuntimeError) as e:
        return f"❌ Error: {e}"
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()


def find_vehicle_by_number(number):
    try:
        conn = _get_conn_or_raise()
        cursor = conn.cursor(dictionary=True, buffered=True)
        cursor.execute("SELECT * FROM ParkingData WHERE regnumber = %s", (number,))
        result = cursor.fetchone()
        return result  # dict or None
    except (Error, RuntimeError) as e:
        return f"❌ Error: {e}"
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()


# ─────────────────────────────────────────────
# Camera image processing
# ─────────────────────────────────────────────

def process_in_camera_image(image):
    from FrameReader import detect_number_plates_from_image

    plates = detect_number_plates_from_image(image)
    cleaned_plates = [clean_plate_text(p) for p in plates if p.strip()]

    if not cleaned_plates:
        return ["⚠️ No valid number plates detected."]

    try:
        conn = _get_conn_or_raise()
        cursor = conn.cursor()
        response = []

        for reg in cleaned_plates:
            # Log the entry
            cursor.execute(
                "INSERT INTO Entries (regnumber, entry_type) VALUES (%s, 'IN')",
                (reg,)
            )
            # Use consistent SQL-side normalisation for lookup
            cursor.execute(
                "SELECT * FROM ParkingData WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                (reg,)
            )
            if cursor.fetchone():
                cursor.execute(
                    "UPDATE ParkingData SET parkstatus = 'IN' "
                    "WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                    (reg,)
                )
                response.append(f"✅ Vehicle '{reg}' marked as IN.")
            else:
                response.append(f"⚠️ Vehicle '{reg}' not registered.")

        conn.commit()
        return response

    except (Error, RuntimeError) as e:
        return [f"❌ Error: {e}"]
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()


def process_out_camera_image(image):
    from FrameReader import detect_number_plates_from_image

    plates = detect_number_plates_from_image(image)
    cleaned_plates = [clean_plate_text(p) for p in plates if p.strip()]

    if not cleaned_plates:
        return ["⚠️ No valid number plates detected."]

    try:
        conn = _get_conn_or_raise()
        cursor = conn.cursor()
        messages = []

        for reg in cleaned_plates:
            if not reg:
                messages.append("❌ Empty or unreadable plate detected.")
                continue

            # Log the exit — use same normalised lookup as IN
            cursor.execute(
                "INSERT INTO Entries (regnumber, entry_type) VALUES (%s, 'OUT')",
                (reg,)
            )
            cursor.execute(
                "SELECT * FROM ParkingData WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                (reg,)
            )
            if cursor.fetchone():
                cursor.execute(
                    "UPDATE ParkingData SET parkstatus = 'OUT' "
                    "WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                    (reg,)
                )
                messages.append(f"✅ Vehicle '{reg}' marked as OUT.")
            else:
                messages.append(f"⚠️ Vehicle '{reg}' not registered.")

        conn.commit()
        return messages

    except (Error, RuntimeError) as e:
        return [f"❌ Error: {e}"]
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()


# ─────────────────────────────────────────────
# Report generation
# ─────────────────────────────────────────────

def generate_parking_report(selected_date):
    try:
        reports_dir = os.path.join(os.getcwd(), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        conn = _get_conn_or_raise()
        cursor = conn.cursor(dictionary=True)

        date_str = selected_date.strftime('%Y-%m-%d')
        filename = f"parking_report_{date_str}.csv"
        filepath = os.path.join(reports_dir, filename)

        with open(filepath, mode='w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([f"VisionPark Report for {date_str}"])
            writer.writerow([])

            # 1. All entries for the selected date
            writer.writerow(["All Entries (IN/OUT)"])
            cursor.execute(
                "SELECT * FROM Entries WHERE DATE(timestamp) = %s ORDER BY timestamp",
                (date_str,)
            )
            entries = cursor.fetchall()
            if entries:
                writer.writerow(["RegNumber", "Entry Type", "Timestamp"])
                for row in entries:
                    writer.writerow([row['regnumber'], row['entry_type'], row['timestamp']])
            else:
                writer.writerow(["No entries found for this date."])
            writer.writerow([])

            # 2. Vehicles currently parked
            writer.writerow(["Vehicles Currently in Parking"])
            cursor.execute("""
                SELECT regnumber FROM Entries
                GROUP BY regnumber
                HAVING SUM(entry_type = 'IN') > SUM(entry_type = 'OUT')
            """)
            parked_vehicles = cursor.fetchall()
            if parked_vehicles:
                writer.writerow(["Owner Name", "Vehicle Type", "Reg Number"])
                for row in parked_vehicles:
                    reg = row['regnumber']
                    cursor.execute(
                        "SELECT custname, vehicletype FROM ParkingData "
                        "WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                        (reg,)
                    )
                    owner_info = cursor.fetchone()
                    if owner_info:
                        writer.writerow([owner_info['custname'], owner_info['vehicletype'], reg])
                    else:
                        writer.writerow(["Unregistered", "Unknown", reg])
            else:
                writer.writerow(["No vehicles are currently parked."])
            writer.writerow([])

            # 3. Unregistered vehicles in parking
            writer.writerow(["Unregistered Vehicles Present"])
            unregistered = []
            for row in parked_vehicles:
                reg = row['regnumber']
                cursor.execute(
                    "SELECT 1 FROM ParkingData WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s",
                    (reg,)
                )
                if not cursor.fetchone():
                    unregistered.append(reg)

            if unregistered:
                writer.writerow(["Vehicle Number"])
                for reg in unregistered:
                    writer.writerow([reg])
            else:
                writer.writerow(["No unregistered vehicles currently in parking."])
            writer.writerow([])

        return f"✅ Report generated successfully: {filename}"

    except (Error, RuntimeError) as e:
        return f"❌ Error generating report: {e}"
    finally:
        if 'cursor' in dir():
            cursor.close()
        if 'conn' in dir() and conn:
            conn.close()