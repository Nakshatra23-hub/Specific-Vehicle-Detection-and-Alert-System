# actions.py
from db_connection import get_db_connection
from mysql.connector import Error

def add_customer(custname, vehicletype, regnumber):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO ParkingData (custname, vehicletype, parkstatus, regnumber)
            VALUES (%s, %s, %s, %s)
        """, (custname, vehicletype, "OUT", regnumber))
        conn.commit()
        return "Customer added successfully."
    except Error as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        conn.close()

def find_customer_by_name(name):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM ParkingData WHERE custname = %s", (name,))
        data = cursor.fetchone()
        if data:
            return data  # Returning tuple
        else:
            return None
    except Error as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        conn.close()

def find_vehicle_by_number(number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM ParkingData WHERE regnumber = %s", (number,))
        result = cursor.fetchone()
        return result  # Returning dictionary (for flexibility in the future)
    except Error as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        conn.close()


from FrameReader import detect_number_plates_from_image
import re
from datetime import datetime

def clean_plate_text(plate: str) -> str:
    # Remove all non-alphanumeric and make lowercase
    return re.sub(r'[^a-zA-Z0-9]', '', plate).lower()

def process_in_camera_image(image):
    plates = detect_number_plates_from_image(image)
    cleaned_plates = [clean_plate_text(p) for p in plates]

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        response = []

        for reg in cleaned_plates:
            # Insert entry into Entries table
            cursor.execute("""
                INSERT INTO Entries (regnumber, entry_type)
                VALUES (%s, 'IN')
            """, (reg,))

            # Check and update ParkingData
            cursor.execute("SELECT * FROM ParkingData WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s", (reg,))
            if cursor.fetchone():
                cursor.execute("""
                    UPDATE ParkingData SET parkstatus = 'IN' 
                    WHERE LOWER(REPLACE(regnumber, ' ', '')) = %s
                """, (reg,))
                response.append(f"✅ Vehicle '{reg}' marked as IN.")
            else:
                response.append(f"⚠️ Vehicle '{reg}' not registered.")

        conn.commit()
        return response if response else ["⚠️ No valid number plates detected."]
    except Error as e:
        return [f"❌ Error: {e}"]
    finally:
        cursor.close()
        conn.close()

def process_out_camera_image(image):
    from FrameReader import detect_number_plates_from_image

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        plates = detect_number_plates_from_image(image)

        messages = []

        for plate in plates:
            clean_plate = (
                ''.join(filter(str.isalnum, plate)).lower()
            )

            if not clean_plate:
                messages.append("❌ Empty or unreadable plate detected.")
                continue

            # Insert entry log
            cursor.execute(
                "INSERT INTO Entries (regnumber, entry_type) VALUES (%s, %s)",
                (clean_plate, "OUT")
            )

            # Update park status if customer exists
            cursor.execute(
                "SELECT * FROM ParkingData WHERE regnumber = %s",
                (clean_plate,)
            )
            if cursor.fetchone():
                cursor.execute(
                    "UPDATE ParkingData SET parkstatus = 'OUT' WHERE regnumber = %s",
                    (clean_plate,)
                )
                messages.append(f"✅ Vehicle '{clean_plate}' marked as OUT.")
            else:
                messages.append(f"⚠️ Vehicle '{clean_plate}' not registered.")

        conn.commit()
        return messages

    except Error as e:
        return [f"❌ Error: {e}"]
    finally:
        cursor.close()
        conn.close()



import csv
import os
from datetime import datetime

def generate_parking_report(selected_date):
    try:
        # Ensure the reports folder exists
        reports_dir = os.path.join(os.getcwd(), "reports")
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)

        conn = get_db_connection()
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
            cursor.execute("""
                SELECT * FROM Entries 
                WHERE DATE(timestamp) = %s
                ORDER BY timestamp
            """, (date_str,))
            entries = cursor.fetchall()
            if entries:
                writer.writerow(["RegNumber", "Entry Type", "Timestamp"])
                for row in entries:
                    writer.writerow([row['regnumber'], row['entry_type'], row['timestamp']])
            else:
                writer.writerow(["No entries found for this date."])
            writer.writerow([])

            # 2. Vehicles currently parked based on IN and OUT log balance
            writer.writerow(["Vehicles Currently in Parking"])
            cursor.execute("""
                SELECT regnumber
                FROM Entries
                GROUP BY regnumber
                HAVING SUM(entry_type = 'IN') > SUM(entry_type = 'OUT')
            """)
            parked_vehicles = cursor.fetchall()

            if parked_vehicles:
                writer.writerow(["Owner Name", "Vehicle Type", "Reg Number"])
                for row in parked_vehicles:
                    reg = row['regnumber']
                    # Try to get owner info if registered
                    cursor.execute("""
                        SELECT custname, vehicletype FROM ParkingData WHERE regnumber = %s
                    """, (reg,))
                    owner_info = cursor.fetchone()
                    if owner_info:
                        writer.writerow([owner_info['custname'], owner_info['vehicletype'], reg])
                    else:
                        writer.writerow(["Unregistered", "Unknown", reg])
            else:
                writer.writerow(["No vehicles are currently parked."])
            writer.writerow([])


            # 3. Unregistered Vehicles Currently in Parking
            writer.writerow(["Unregistered Vehicles Present"])

            # First, get all vehicles currently parked based on IN > OUT
            cursor.execute("""
                SELECT regnumber
                FROM Entries
                GROUP BY regnumber
                HAVING SUM(entry_type = 'IN') > SUM(entry_type = 'OUT')
            """)
            all_parked = cursor.fetchall()

            unregistered = []
            for row in all_parked:
                reg = row['regnumber']
                cursor.execute("SELECT 1 FROM ParkingData WHERE regnumber = %s", (reg,))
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
    except Error as e:
        return f"❌ Error generating report: {e}"
    finally:
        cursor.close()
        conn.close()
