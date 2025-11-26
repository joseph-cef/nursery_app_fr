# database.py
import sqlite3
from pathlib import Path

DB_NAME = "nursery.db"

def connect_db():
    """Retourne une connexion SQLite (fichier dans le dossier courant)."""
    db_path = Path(__file__).parent / DB_NAME
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row  # للسماح بالوصول إلى الأعمدة بالأسماء
    return conn

def init_db():
    """Crée les tables si elles n'existent pas encore."""
    conn = connect_db()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS parents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        address TEXT,
        email TEXT
    );

    CREATE TABLE IF NOT EXISTS children (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT,
        dob TEXT,
        parent_id INTEGER,
        FOREIGN KEY (parent_id) REFERENCES parents(id)
    );

    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        child_id INTEGER,
        date TEXT,
        check_in TEXT,
        check_out TEXT,
        FOREIGN KEY (child_id) REFERENCES children(id)
    );

    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        parent_id INTEGER,
        amount REAL,
        status TEXT,
        date TEXT,
        due_date TEXT,
        description TEXT,
        FOREIGN KEY (parent_id) REFERENCES parents(id)
    );
    """)
    conn.commit()
    conn.close()