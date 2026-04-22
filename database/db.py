#vk
import mysql.connector

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="vedika",
        database="attendance_system"
    )

conn = connect_db()
cursor = conn.cursor(buffered=True)   # ✅ FIX HERE

def reconnect():
    global conn, cursor
    try:
        conn.ping(reconnect=True, attempts=3, delay=2)
    except:
        conn = connect_db()
        cursor = conn.cursor(buffered=True)   # ✅ FIX HERE
