from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'secup_secret_key_2024'

def init_db():
    conn = sqlite3.connect('secup.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Active'
    )''')
    # Add a default admin user (password: admin123)
    default_pw = hashlib.sha256('admin123'.encode()).hexdigest()
    try:
        c.execute("INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)",
                  ('admin', default_pw, 'Admin', 'Active'))
        c.execute("INSERT INTO users (username, password, role, status) VALUES (?, ?, ?, ?)",
                  ('officer1', hashlib.sha256('officer123'.encode()).hexdigest(), 'Traffic Police', 'Active'))
    except:
        pass
    conn.commit()
    conn.close()

@app.route('/', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = hashlib.sha256(request.form['password'].encode()).hexdigest()
        conn = sqlite3.connect('secup.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=? AND status='Active'", (username, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            return redirect(url_for('dashboard'))
        else:
            error = 'Invalid username or password'
    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html', username=session['username'], role=session['role'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)