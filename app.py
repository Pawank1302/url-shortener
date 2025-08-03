
from flask import Flask, request, redirect, render_template, flash
import sqlite3
import random
import string
import os

app = Flask(__name__)
app.secret_key = 'secretkey'

DB_FILE = 'urls.db'

def init_db():
    if not os.path.exists(DB_FILE):
        with sqlite3.connect(DB_FILE) as conn:
            conn.execute('CREATE TABLE urls (short TEXT PRIMARY KEY, long TEXT)')
init_db()

def generate_short_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        long_url = request.form['long_url']
        short_code = generate_short_code()
        with sqlite3.connect(DB_FILE) as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO urls (short, long) VALUES (?, ?)", (short_code, long_url))
            conn.commit()
        flash(f'Short URL: {request.host_url}{short_code}', 'success')
    return render_template('index.html')

@app.route('/<short_code>')
def redirect_short_url(short_code):
    with sqlite3.connect(DB_FILE) as conn:
        cur = conn.cursor()
        cur.execute("SELECT long FROM urls WHERE short = ?", (short_code,))
        row = cur.fetchone()
        if row:
            return redirect(row[0])
        else:
            return "Invalid short URL", 404

if __name__ == '__main__':
    app.run(debug=True)
