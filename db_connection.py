import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
 
load_dotenv()  # Load variables from .env file
 
DB_CONFIG = {
    'host':     os.getenv('DB_HOST', 'localhost'),
    'user':     os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'visionpark')
}
 
def get_db_connection():
    """Establishes and returns a database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"❌ Error while connecting to MySQL: {e}")
    return None
 
def close_connection(connection):
    """Closes the database connection."""
    if connection and connection.is_connected():
        connection.close()