import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from logs import log_action

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_USERS = os.path.join(BASE_DIR, 'instance', 'users.db')

def init_users_db():
    if not os.path.exists(os.path.dirname(DB_USERS)):
        os.makedirs(os.path.dirname(DB_USERS))
    
    conn = sqlite3.connect(DB_USERS)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE,
            password TEXT
        )
    ''')
    conn.commit()
    conn.close()

def register_user(login, password):
    try:
        conn = sqlite3.connect(DB_USERS)
        cursor = conn.cursor()
        hashed_pw = generate_password_hash(password)
        cursor.execute("INSERT INTO users (login, password) VALUES (?, ?)", (login, hashed_pw))
        conn.commit()
        log_action(login, "Registration", "Success")
        return True
    except Exception as e:
        log_action(login, "Registration", f"Failed: {str(e)}")
        return False
    finally:
        conn.close()

def login_user(login, password):
    conn = sqlite3.connect(DB_USERS)
    cursor = conn.cursor()
    cursor.execute("SELECT password FROM users WHERE login = ?", (login,))
    user = cursor.fetchone()
    conn.close()
    
    if user and check_password_hash(user[0], password):
        log_action(login, "Login", "Success")
        return True
    log_action(login, "Login", "Failed")
    return False