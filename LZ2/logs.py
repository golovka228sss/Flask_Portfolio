import sqlite3
import os
from datetime import datetime

# Определяем путь к папке проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_LOGS = os.path.join(BASE_DIR, 'instance', 'logs.db')

def init_logs_db():
    if not os.path.exists(os.path.dirname(DB_LOGS)):
        os.makedirs(os.path.dirname(DB_LOGS))
    
    conn = sqlite3.connect(DB_LOGS)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT,
            date TEXT,
            time TEXT,
            action TEXT,
            result TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_action(login, action, result):
    conn = sqlite3.connect(DB_LOGS)
    cursor = conn.cursor()
    now = datetime.now()
    cursor.execute(
        "INSERT INTO logs (login, date, time, action, result) VALUES (?, ?, ?, ?, ?)",
        (str(login), now.strftime("%Y-%m-%d"), now.strftime("%H:%M:%S"), action, result)
    )
    conn.commit()
    conn.close()