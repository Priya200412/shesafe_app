import sqlite3
from datetime import datetime

# ✅ Create users and contacts tables
def init_db():
    conn = sqlite3.connect('shesafe.db')
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            phone TEXT,
            password TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            contact_number TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()
    conn.close()

# ✅ Add a new user with contacts
def add_user(username, phone, password, contacts):
    try:
        conn = sqlite3.connect('shesafe.db')
        c = conn.cursor()

        c.execute("INSERT INTO users (username, phone, password) VALUES (?, ?, ?)", 
                  (username, phone, password))
        user_id = c.lastrowid

        for contact in contacts:
            c.execute("INSERT INTO contacts (user_id, contact_number) VALUES (?, ?)", 
                      (user_id, contact))

        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ✅ Validate login
def validate_login(username, password):
    conn = sqlite3.connect('shesafe.db')
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE LOWER(username) = LOWER(?) AND password = ?", 
              (username, password))
    user = c.fetchone()
    conn.close()
    return user is not None

# ✅ Get contacts for a user
def get_contacts(username):
    conn = sqlite3.connect('shesafe.db')
    c = conn.cursor()

    c.execute("SELECT id FROM users WHERE LOWER(username) = LOWER(?)", (username,))
    user = c.fetchone()
    if user:
        user_id = user[0]
        c.execute("SELECT contact_number FROM contacts WHERE user_id = ?", (user_id,))
        contacts = [row[0] for row in c.fetchall()]
        return contacts
    return []

# ✅ Find username by phone (for forgot password)
def find_user_by_phone(phone):
    conn = sqlite3.connect('shesafe.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE phone = ?", (phone,))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

# ✅ Update password (forgot password feature)
def update_password(username, new_password):
    conn = sqlite3.connect('shesafe.db')
    c = conn.cursor()
    c.execute("UPDATE users SET password = ? WHERE username = ?", (new_password, username))
    conn.commit()
    conn.close()
