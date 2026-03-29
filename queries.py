import sqlite3

def get_connection():
    return sqlite3.connect('system_database.db')

# --- Authentication & Session Management ---
def register_user(email, password):
    conn = get_connection(); cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO User (email, password) VALUES (?, ?)", (email, password))
        conn.commit(); return True
    except Exception as e:
        if 'UNIQUE constraint failed' in str(e):
            print("\nEmail already registered!")
        return False
    finally: conn.close()

def register_admin(email, password):
    conn = get_connection(); cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Admin (email, password) VALUES (?, ?)", (email, password))
        conn.commit(); return True
    except Exception as e:
        if 'UNIQUE constraint failed' in str(e):
            print("\nEmail already registered!")
        return False
    finally: conn.close()

def admin_login(email, password):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT admin_id FROM Admin WHERE email = ? AND password = ?", (email, password))
    res = cursor.fetchone(); conn.close(); return res

def user_login(email, password):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT user_id, email FROM User WHERE email = ? AND password = ?", (email, password))
    res = cursor.fetchone(); conn.close(); return res

# --- Data Handling (Status: Under Investigation) ---
def submit_report_by_email(email, phone_number, reason):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM User WHERE email = ?", (email,))
    user = cursor.fetchone()
    if user:
        u_id = user[0]
        cursor.execute("INSERT OR IGNORE INTO Phone_Number (phone_number) VALUES (?)", (phone_number,))
        cursor.execute("SELECT number_id, is_domestic, register_date, usage_period FROM Phone_Number WHERE phone_number = ?", (phone_number,))
        row = cursor.fetchone()
        n_id = row[0]
        is_domestic, reg_date, usage = row[1], row[2], row[3]

        cursor.execute('''
            SELECT COUNT(*) FROM Report R
            JOIN Phone_Number P ON R.number_id = P.number_id
            WHERE P.phone_number = ?
        ''', (phone_number,))
        count = cursor.fetchone()[0]

        short_usage = False
        if usage:
            usage_lower = usage.lower()
            if 'month' in usage_lower:
                try:
                    months = int(usage_lower.split()[0])
                    if months < 3: short_usage = True
                except: pass
            elif 'year' not in usage_lower:
                short_usage = True
        else:
            short_usage = True

        not_domestic = not is_domestic

        if is_domestic is None:
            if count >= 3:
                status = 'Likely Scam'
            else:
                status = 'Under Investigation'
        elif count >= 3:
            status = 'Likely Scam'
        elif not_domestic and short_usage:
            status = 'Scam'
        elif not_domestic or short_usage:
            status = 'Under Investigation'
        else:
            status = 'Not Scam'

        cursor.execute("INSERT INTO Report (user_id, number_id, report_reason, report_status) VALUES (?, ?, ?, ?)",
                       (u_id, n_id, reason, status))
        conn.commit()
    conn.close()
# --- Window Functions (Dashboard & Ranking) ---
def get_admin_dashboard():
    conn = get_connection(); cursor = conn.cursor()
    query = '''
        SELECT ROW_NUMBER() OVER (ORDER BY R.report_id) as display_id,
        U.email, P.phone_number, R.report_reason, R.report_status
        FROM Report R JOIN User U ON R.user_id = U.user_id JOIN Phone_Number P ON R.number_id = P.number_id
    '''
    cursor.execute(query); res = cursor.fetchall(); conn.close(); return res

def get_risk_ranking():
    """Window Function: Ranking phone risk."""
    conn = get_connection(); cursor = conn.cursor()
    query = '''
        SELECT phone_number, 
               COUNT(R.report_id) as report_count,
               RANK() OVER (ORDER BY COUNT(R.report_id) DESC) as risk_rank
        FROM Phone_Number P
        LEFT JOIN Report R ON P.number_id = R.number_id
        GROUP BY P.phone_number
        HAVING report_count > 0
    '''
    cursor.execute(query); res = cursor.fetchall(); conn.close(); return res

def update_report_status(display_id, new_status, admin_id):
    conn = get_connection(); cursor = conn.cursor()
    find_id = 'SELECT report_id FROM (SELECT report_id, ROW_NUMBER() OVER (ORDER BY report_id) as row_num FROM Report) WHERE row_num = ?'
    cursor.execute(find_id, (display_id,))
    target = cursor.fetchone()
    if target:
        cursor.execute("UPDATE Report SET report_status = ?, checked_by_admin = ? WHERE report_id = ?", 
                       (new_status, admin_id, target[0]))
        conn.commit(); conn.close(); return True
    conn.close(); return False

def reset_database():
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = OFF")
    for t in ['Report', 'Phone_Number', 'User', 'Admin']: cursor.execute(f"DELETE FROM {t}")
    cursor.execute("DELETE FROM sqlite_sequence"); conn.commit(); conn.close(); return True

def check_phone_number(phone_number):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute('''
        SELECT phone_number, is_domestic, register_date, usage_period
        FROM Phone_Number WHERE phone_number = ?
    ''', (phone_number,))
    res = cursor.fetchone()

    if not res:
        cursor.execute('''
            SELECT COUNT(*) FROM Report R
            JOIN Phone_Number P ON R.number_id = P.number_id
            WHERE P.phone_number = ?
        ''', (phone_number,))
        count = cursor.fetchone()[0]
        conn.close()
        if count >= 3:
            return (phone_number, None, None, None, 'Likely Scam')
        return (phone_number, None, None, None, 'Under Investigation')

    phone, is_domestic, reg_date, usage = res

    if is_domestic is None:
        cursor.execute('''
            SELECT COUNT(*) FROM Report R
            JOIN Phone_Number P ON R.number_id = P.number_id
            WHERE P.phone_number = ?
        ''', (phone_number,))
        count2 = cursor.fetchone()[0]
        conn.close()
        if count2 >= 3:
            return (phone, None, None, None, 'Likely Scam')
        return (phone, None, None, None, 'Under Investigation')

    cursor.execute('''
        SELECT COUNT(*) FROM Report R
        JOIN Phone_Number P ON R.number_id = P.number_id
        WHERE P.phone_number = ?
    ''', (phone_number,))
    count = cursor.fetchone()[0]

    short_usage = False
    if usage:
        usage_lower = usage.lower()
        if 'month' in usage_lower:
            try:
                months = int(usage_lower.split()[0])
                if months < 3: short_usage = True
            except: pass
        elif 'year' not in usage_lower:
            short_usage = True
    else:
        short_usage = True

    not_domestic = not is_domestic

    if count >= 3:
        conn.close()
        return (phone, is_domestic, reg_date, usage, 'Likely Scam')
    elif not_domestic and short_usage:
        conn.close()
        return (phone, is_domestic, reg_date, usage, 'Scam')
    elif not_domestic or short_usage:
        conn.close()
        return (phone, is_domestic, reg_date, usage, 'Under Investigation')
    else:
        conn.close()
        return (phone, is_domestic, reg_date, usage, 'Not Scam')
def get_user_check_history(email):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute('''
        SELECT P.phone_number, R.report_reason, R.report_status, R.report_date
        FROM Report R
        JOIN User U ON R.user_id = U.user_id
        JOIN Phone_Number P ON R.number_id = P.number_id
        WHERE U.email = ?
        ORDER BY R.report_date DESC
    ''', (email,))
    res = cursor.fetchall(); conn.close(); return res

def generate_user_ids():
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute('''
        WITH RECURSIVE user_sequence(id) AS (
            SELECT 1
            UNION ALL
            SELECT id + 1
            FROM user_sequence
            WHERE id < (SELECT COUNT(*) FROM User)
        )
        SELECT u.user_id, u.email, s.id as sequence_id
        FROM user_sequence s
        JOIN User u ON u.user_id = s.id
    ''')
    res = cursor.fetchall(); conn.close(); return res
def edit_report_phone(email, old_phone, new_phone):
    conn = get_connection(); cursor = conn.cursor()
    cursor.execute("SELECT user_id FROM User WHERE email = ?", (email,))
    user = cursor.fetchone()
    if user:
        cursor.execute("INSERT OR IGNORE INTO Phone_Number (phone_number) VALUES (?)", (new_phone,))
        cursor.execute("SELECT number_id FROM Phone_Number WHERE phone_number = ?", (new_phone,))
        new_number_id = cursor.fetchone()[0]
        cursor.execute('''
            UPDATE Report SET number_id = ?
            WHERE user_id = ? AND number_id = (
                SELECT number_id FROM Phone_Number WHERE phone_number = ?
            )
        ''', (new_number_id, user[0], old_phone))
        conn.commit(); conn.close(); return True
    conn.close(); return False