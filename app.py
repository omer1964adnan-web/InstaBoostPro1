from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import os
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'instaboost_pro_secret_key_2024'

# Veritabanı başlatma
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Kullanıcılar tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  full_name TEXT NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Instagram istekleri tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS instagram_requests
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  instagram_username TEXT NOT NULL,
                  instagram_password TEXT NOT NULL,
                  follower_count INTEGER NOT NULL,
                  status TEXT DEFAULT 'pending',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(user_id) REFERENCES users(id))''')
    
    # Admin tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS admin
                 (id INTEGER PRIMARY KEY,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL)''')
    
    # DM mesajları tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS dm_messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  message TEXT NOT NULL,
                  is_admin BOOLEAN DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY(user_id) REFERENCES users(id))''')
    
    # Varsayılan admin kullanıcısı
    c.execute("INSERT OR IGNORE INTO admin (id, username, password) VALUES (1, 'eminomer906@gmail.com', 'emin1234sensin')")
    
    conn.commit()
    conn.close()

# Ana sayfa
@app.route('/')
def index():
    return render_template('index.html')

# Giriş sayfası
@app.route('/login')
def login():
    return render_template('login.html')

# Kayıt sayfası
@app.route('/register')
def register():
    return render_template('register.html')

# Admin paneline giriş
@app.route('/admin')
def admin():
    return render_template('admin.html')

# Kullanıcı kayıt API
@app.route('/api/register', methods=['POST'])
def api_register():
    try:
        data = request.get_json()
        full_name = data.get('fullName')
        email = data.get('email')
        username = data.get('username')
        password = data.get('password')
        
        # LocalStorage'a kullanıcıyı kaydet
        user_data = {
            'id': datetime.now().timestamp(),
            'full_name': full_name,
            'email': email,
            'username': username,
            'registerTime': datetime.now().strftime('%d.%m.%Y %H:%M'),
            'loginTime': datetime.now().strftime('%d.%m.%Y %H:%M')
        }
        
        # Mevcut kullanıcıları al
        users = []
        if os.path.exists('users.json'):
            with open('users.json', 'r', encoding='utf-8') as f:
                users = json.load(f)
        
        # Kullanıcıyı ekle
        users.append(user_data)
        
        # Kullanıcıları kaydet
        with open('users.json', 'w', encoding='utf-8') as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True, 
            'message': 'Kayıt başarılı!',
            'user': user_data
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Kayıt sırasında hata: {str(e)}'
        })

# Instagram istek API
@app.route('/api/instagram-request', methods=['POST'])
def api_instagram_request():
    try:
        data = request.get_json()
        instagram_username = data.get('instagram_username')
        instagram_password = data.get('instagram_password')
        follower_count = data.get('follower_count')
        user_id = data.get('user_id', 'guest')
        username = data.get('username', 'Misafir')
        
        # İsteği kaydet
        request_data = {
            'id': datetime.now().timestamp(),
            'user_id': user_id,
            'username': username,
            'instagram_username': instagram_username,
            'instagram_password': instagram_password,
            'follower_count': follower_count,
            'status': 'pending',
            'timestamp': datetime.now().strftime('%d.%m.%Y %H:%M')
        }
        
        # Mevcut istekleri al
        requests = []
        if os.path.exists('requests.json'):
            with open('requests.json', 'r', encoding='utf-8') as f:
                requests = json.load(f)
        
        # İsteği ekle
        requests.append(request_data)
        
        # İstekleri kaydet
        with open('requests.json', 'w', encoding='utf-8') as f:
            json.dump(requests, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': 'İsteğiniz alındı! Takipçiler 1-24 saat içinde gelecektir.'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'İstek gönderilirken hata: {str(e)}'
        })

# DM mesaj API
@app.route('/api/send-dm', methods=['POST'])
def api_send_dm():
    try:
        data = request.get_json()
        message = data.get('message')
        user_id = data.get('user_id', 'guest')
        username = data.get('username', 'Misafir')
        
        # Mesajı kaydet
        message_data = {
            'id': datetime.now().timestamp(),
            'user_id': user_id,
            'username': username,
            'message': message,
            'type': 'user',
            'timestamp': datetime.now().strftime('%d.%m.%Y %H:%M')
        }
        
        # Mevcut mesajları al
        messages = []
        if os.path.exists('messages.json'):
            with open('messages.json', 'r', encoding='utf-8') as f:
                messages = json.load(f)
        
        # Mesajı ekle
        messages.append(message_data)
        
        # Mesajları kaydet
        with open('messages.json', 'w', encoding='utf-8') as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'success': True,
            'message': 'Mesajınız gönderildi!'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Mesaj gönderilirken hata: {str(e)}'
        })

# Admin veri API
@app.route('/api/admin/data')
def api_admin_data():
    try:
        data = {}
        
        # Kullanıcıları yükle
        if os.path.exists('users.json'):
            with open('users.json', 'r', encoding='utf-8') as f:
                data['users'] = json.load(f)
        else:
            data['users'] = []
        
        # İstekleri yükle
        if os.path.exists('requests.json'):
            with open('requests.json', 'r', encoding='utf-8') as f:
                data['requests'] = json.load(f)
        else:
            data['requests'] = []
        
        # Mesajları yükle
        if os.path.exists('messages.json'):
            with open('messages.json', 'r', encoding='utf-8') as f:
                data['messages'] = json.load(f)
        else:
            data['messages'] = []
        
        return jsonify(data)
        
    except Exception as e:
        return jsonify({
            'error': f'Veri yüklenirken hata: {str(e)}'
        })

if __name__ == '__main__':
    # JSON dosyalarını başlat
    for file in ['users.json', 'requests.json', 'messages.json']:
        if not os.path.exists(file):
            with open(file, 'w', encoding='utf-8') as f:
                json.dump([], f)
    
    app.run(debug=True, host='0.0.0.0', port=5000)