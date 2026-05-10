from flask import Flask, render_template, request, redirect, url_for, session, abort
from datetime import timedelta
import sqlite3
import os
from auth import init_users_db, register_user, login_user
from logs import init_logs_db, log_action

app = Flask(__name__)
# В реальном проекте SECRET_KEY должен быть в .env
app.secret_key = "VERY_SECRET_KEY_FOR_LAB_4" 

# Сессия живет 3 минуты бездействия
app.permanent_session_lifetime = timedelta(minutes=3)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PORTFOLIO = os.path.join(BASE_DIR, 'instance', 'portfolio.db')

def init_portfolio_db():
    if not os.path.exists(os.path.dirname(DB_PORTFOLIO)):
        os.makedirs(os.path.dirname(DB_PORTFOLIO))
    conn = sqlite3.connect(DB_PORTFOLIO)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS portfolios (
            login TEXT PRIMARY KEY,
            full_name TEXT,
            short_info TEXT,
            long_info TEXT,
            projects TEXT
        )
    ''')
    conn.close()

@app.before_request
def make_session_permanent():
    session.permanent = True

@app.route('/')
def index():
    conn = sqlite3.connect(DB_PORTFOLIO)
    portfolios = conn.execute("SELECT * FROM portfolios").fetchall()
    conn.close()
    return render_template('index.html', portfolios=portfolios)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if register_user(request.form['login'], request.form['password']):
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if login_user(request.form['login'], request.form['password']):
            session['user'] = request.form['login']
            return redirect(url_for('edit_portfolio'))
    return render_template('login.html')

@app.route('/edit', methods=['GET', 'POST'])
def edit_portfolio():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    login = session['user']
    conn = sqlite3.connect(DB_PORTFOLIO)
    
    if request.method == 'POST':
        conn.execute('''
            INSERT OR REPLACE INTO portfolios VALUES (?, ?, ?, ?, ?)
        ''', (login, request.form['name'], request.form['short'], 
              request.form['long'], request.form['projects']))
        conn.commit()
        log_action(login, "Edit Portfolio", "Success")
        return redirect(url_for('index'))
    
    user_data = conn.execute("SELECT * FROM portfolios WHERE login = ?", (login,)).fetchone()
    conn.close()
    return render_template('edit.html', data=user_data)

@app.route('/logout')
def logout():
    log_action(session.get('user', 'Guest'), "Logout", "Success")
    session.clear()
    return redirect(url_for('index'))

@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    # Сначала инициализируем все БД
    init_logs_db()
    init_users_db()
    init_portfolio_db()
    
    # Запуск с SSL (HTTPS)
    # Потребуется библиотека: pip install pyopenssl
    app.run(debug=True, ssl_context='adhoc')