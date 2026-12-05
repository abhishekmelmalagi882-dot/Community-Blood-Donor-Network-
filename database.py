import sqlite3
from pathlib import Path

# Database file location
DB_NAME = Path(__file__).with_name("blood_donor.db")


# Connect to database
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def init_db():

    conn = get_connection()

    conn.executescript("""

        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'donor',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            full_name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT,
            blood_group TEXT NOT NULL,
            mobile TEXT NOT NULL,
            state TEXT NOT NULL,
            district TEXT NOT NULL,
            area TEXT NOT NULL,
            last_donation_date TEXT,
            available INTEGER DEFAULT 1,
            consent INTEGER DEFAULT 0,
            last_confirmed_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (user_id) REFERENCES users(id)
        );


        CREATE TABLE IF NOT EXISTS emergency_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            units INTEGER NOT NULL,
            hospital_name TEXT NOT NULL,
            hospital_location TEXT NOT NULL,
            contact_number TEXT NOT NULL,
            emergency_level TEXT NOT NULL,
            required_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );


        CREATE TABLE IF NOT EXISTS availability_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_id INTEGER NOT NULL,
            confirmation_date TEXT DEFAULT CURRENT_TIMESTAMP,
            availability INTEGER NOT NULL,

            FOREIGN KEY (donor_id) REFERENCES donors(id)
        );
	CREATE TABLE IF NOT EXISTS medical_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
    	    donor_id INTEGER NOT NULL,

   	    filename TEXT NOT NULL,
   	    file_type TEXT NOT NULL,
    	    file_data BLOB NOT NULL,

    	    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,

    	    review_status TEXT DEFAULT 'Pending Review',

    	    reviewer_name TEXT,
    	    reviewer_organization TEXT,
    	    reviewed_at TEXT,
    	    review_notes TEXT,

    	    FOREIGN KEY (donor_id)
            REFERENCES donors(id)
	 );

    """)

    # Add verification column to existing database
    donor_columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(donors)"
        ).fetchall()
    }

    if "needs_reconfirmation" not in donor_columns:

        conn.execute("""
            ALTER TABLE donors
            ADD COLUMN needs_reconfirmation INTEGER NOT NULL DEFAULT 0
        """)

    # Identify donors whose confirmation is older than 30 days
    conn.execute("""
        UPDATE donors
        SET needs_reconfirmation = 1,
            available = 0
        WHERE available = 1
        AND (
            last_confirmed_at IS NULL
            OR julianday(last_confirmed_at)
               < julianday('now', '-30 days')
        )
    """)
    conn.commit()
    conn.close()


# Initialize database
if __name__ == "__main__":
    init_db()
    print("Database created successfully!")
    print("All database tables are ready.")