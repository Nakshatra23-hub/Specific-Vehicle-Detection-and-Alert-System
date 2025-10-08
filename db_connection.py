# db_connection.py

import mysql.connector
from mysql.connector import Error

# You can store this config in a separate file or use environment variables
DB_CONFIG = {
    'host': 'localhost',         # or '127.0.0.1' if it's running locally
    'user': 'root',              # your MySQL username
    'password': 'uk@123', # your MySQL password
    'database': 'visionpark'        # your database name
}


def get_db_connection():
    """Establishes and returns a database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            print("✅ Connection to MySQL DB successful")
            return connection
    except Error as e:
        print(f"❌ Error while connecting to MySQL: {e}")
        return None

def close_connection(connection):
    """Closes the database connection."""
    if connection and connection.is_connected():
        connection.close()
        print("🔌 MySQL connection closed")


