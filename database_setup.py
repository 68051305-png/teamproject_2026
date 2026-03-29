import sqlite3

def create_tables():
    conn = sqlite3.connect('system_database.db')
    cursor = conn.cursor()

    # เปิดโหมด Foreign Key (เพื่อให้ระบบเช็คความถูกต้องของการเชื่อมตาราง)
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Table: Admin
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            create_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 2. Table: User
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS User (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            create_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 3. Table: Emergency_contact
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Emergency_contact (
            contact_id INTEGER PRIMARY KEY AUTOINCREMENT,
            contact_name TEXT NOT NULL,
            phone_number TEXT,
            description TEXT,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES User (user_id)
        )
    ''')

    # 4. Table: Phone_Number
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Phone_Number (
            number_id INTEGER PRIMARY KEY AUTOINCREMENT,
            phone_number TEXT UNIQUE NOT NULL,
            is_domestic BOOLEAN,
            register_date DATE,
            usage_period TEXT
        )
    ''')

    # 5. Table: Report
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Report (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_status TEXT,
            user_id INTEGER,
            number_id INTEGER,
            report_reason TEXT,
            report_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            checked_by_admin INTEGER,
            FOREIGN KEY (user_id) REFERENCES User (user_id),
            FOREIGN KEY (number_id) REFERENCES Phone_Number (number_id),
            FOREIGN KEY (checked_by_admin) REFERENCES Admin (admin_id)
        )
    ''')

    # 6. Table: Check_History
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Check_History (
            check_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            number_id INTEGER,
            check_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            result TEXT,
            FOREIGN KEY (user_id) REFERENCES User (user_id),
            FOREIGN KEY (number_id) REFERENCES Phone_Number (number_id)
        )
    ''')

    # 7. Table: Number_status_summary
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Number_status_summary (
            status_id INTEGER PRIMARY KEY AUTOINCREMENT,
            number_id INTEGER,
            current_risk_level TEXT,
            total_reports INTEGER DEFAULT 0,
            last_update DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (number_id) REFERENCES Phone_Number (number_id)
        )
    ''')

    # 8. Table: Check_History
    # Insert sample phone data
    cursor.executemany('''
        INSERT OR IGNORE INTO Phone_Number (phone_number, is_domestic, register_date, usage_period)
        VALUES (?, ?, ?, ?)
    ''', [
        ('0812345678', 1, '2020-01-15', '5 years'),
        ('0898765432', 1, '2023-11-01', '1 year'),
        ('0612345678', 0, '2024-03-10', '6 months'),
        ('0799999999', 0, None, None),
        ('0611111111', 0, None, None),
        ('0622222222', 0, '2024-01-01', '2 months'),
        ('0633333333', 0, '2024-02-01', '1 month'),
        ('0644444444', 1, '2019-05-20', '7 years'),
        ('0655555555', 1, '2022-08-15', '2 years'),
        ('0666666666', 0, '2025-01-01', '2 months'),
        ('0677777777', 1, '2021-03-10', '4 years'),
        ('0688888888', 0, None, None),
        ('0699999999', 1, '2023-06-01', '1 year'),
        ('0700000000', 0, '2024-12-01', '2 months'),
        ('0711111111', 1, '2018-09-01', '8 years'),
    ])

    conn.commit()
    conn.close()
    print("Database and Tables created successfully based on the ER Diagram!")

if __name__ == "__main__":
    create_tables()