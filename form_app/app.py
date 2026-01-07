# form_app/app.py
from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime
import os

# Get the directory of the current file
basedir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(basedir, 'template')

app = Flask(__name__, template_folder=template_dir)

# Inisialisasi database
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pendaftar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomor TEXT,
            nama TEXT NOT NULL,
            alamat TEXT,
            hp TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('form.html')

@app.route('/submit', methods=['POST'])
def submit_form():
    try:
        data = request.get_json()
        
        nomor = data.get('nomor', '')
        nama = data.get('nama', '')
        alamat = data.get('alamat', '')
        hp = data.get('hp', '')
        
        # Validasi
        if not nama:
            return jsonify({'success': False, 'message': 'Nama harus diisi'}), 400
        
        # Simpan ke database
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO pendaftar (nomor, nama, alamat, hp)
            VALUES (?, ?, ?, ?)
        ''', (nomor, nama, alamat, hp))
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Data berhasil disimpan!',
            'data': {
                'nomor': nomor,
                'nama': nama,
                'alamat': alamat,
                'hp': hp
            }
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/data')
def view_data():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM pendaftar ORDER BY id DESC')
    rows = cursor.fetchall()
    conn.close()
    
    data = []
    for row in rows:
        data.append({
            'id': row[0],
            'nomor': row[1],
            'nama': row[2],
            'alamat': row[3],
            'hp': row[4],
            'created_at': row[5]
        })
    
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)