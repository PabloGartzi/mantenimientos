# app/db.py

import sqlite3
from app.models import create_tables_sql

DB_NAME = "mantenimientos.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript(create_tables_sql)
    conn.commit()
    conn.close()
