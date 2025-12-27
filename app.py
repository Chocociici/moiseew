from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import random
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'fish_super_secret_2025'
app.config['DATABASE'] = 'fish_game.db'

def init_db():
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY,
                  username TEXT UNIQUE,
                  email TEXT UNIQUE,
                  password TEXT,
                  coins INTEGER DEFAULT 100,
                  about TEXT DEFAULT '',
                  avatar TEXT DEFAULT 'default',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS fish
                 (id INTEGER PRIMARY KEY,
                  user_id INTEGER,
                  name TEXT,
                  fish_image TEXT,
                  color TEXT,
                  region TEXT,
                  x REAL DEFAULT 0.5,
                  y REAL DEFAULT 0.5,
                  message TEXT DEFAULT '',
                  last_message TIMESTAMP,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Добавляем тестового пользователя если нет
    c.execute("SELECT COUNT(*) FROM users WHERE email='user@test.com'")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, email, password, coins) VALUES ('ОсобаяРыбка', 'user@test.com', 'user123', 500)")
    
    conn.commit()
    conn.close()

init_db()

REGIONS = {
    'европа': {'bg': '#151c22', 'name': 'Европа'},
    'азия': {'bg': '#bdcfdf', 'name': 'Азия'},
    'африка': {'bg': '#e0d9bf', 'name': 'Африка'},
    'америка': {'bg': '#bfe0d9', 'name': 'Америка'}
}

REGION_BACKGROUNDS = {
    'европа': 'Europe.png',
    'азия': 'Asia.png',
    'африка': 'Africa.png',
    'америка': 'America.png'
}

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect('/login')
    
    region = session.get('region', 'европа')
    bg_color = REGIONS.get(region, {}).get('bg', '#151c22')
    
    # Получаем информацию о пользователе
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username, coins FROM users WHERE id=?", (session['user_id'],))
    user = c.fetchone()
    conn.close()
    
    if user:
        return render_template('index.html', 
                             bg_color=bg_color,
                             username=user[0],
                             coins=user[1])
    return redirect('/login')

@app.route('/editor')
def editor():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    user = c.fetchone()
    conn.close()
    
    if user:
        return render_template('editor.html', username=user[0])
    return redirect('/login')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/login')
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username, coins, about FROM users WHERE id=?", (session['user_id'],))
    user = c.fetchone()
    conn.close()
    
    if user:
        return render_template('profile.html', 
                             username=user[0],
                             coins=user[1],
                             about=user[2] if user[2] else '')
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = sqlite3.connect('fish_game.db')
        c = conn.cursor()
        c.execute("SELECT id, username, coins FROM users WHERE email=? AND password=?", 
                  (email, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['username'] = user[1]
            session['coins'] = user[2]
            session['region'] = 'европа'
            return redirect('/')
        else:
            return render_template('login.html', error='Неверный email или пароль')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# API
@app.route('/api/user_info')
def user_info():
    if 'user_id' not in session:
        return jsonify({'error': 'Не авторизован'}), 401
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username, coins, about FROM users WHERE id=?", (session['user_id'],))
    user = c.fetchone()
    conn.close()
    
    if user:
        return jsonify({
            'username': user[0],
            'coins': user[1],
            'about': user[2] if user[2] else '',
            'region': session.get('region', 'европа')
        })
    return jsonify({'error': 'Пользователь не найден'})

@app.route('/api/get_fish')
def get_fish():
    if 'user_id' not in session:
        return jsonify([])
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute('''SELECT f.*, u.username as owner_name 
                 FROM fish f 
                 LEFT JOIN users u ON f.user_id = u.id''')
    
    fish_list = []
    for row in c.fetchall():
        fish = {
            'id': row[0],
            'user_id': row[1],
            'name': row[2],
            'image': row[3],
            'color': row[4],
            'region': row[5],
            'x': row[6],
            'y': row[7],
            'message': row[8],
            'owner': row[10] if row[10] else 'Неизвестно'
        }
        fish_list.append(fish)
    
    conn.close()
    return jsonify(fish_list)

@app.route('/api/create_fish', methods=['POST'])
def create_fish():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Не авторизован'})
    
    data = request.json
    name = data.get('name', '')[:8]
    color = data.get('color', '#FFD700')
    region = data.get('region', 'европа')
    
    if not name:
        return jsonify({'success': False, 'error': 'Введите имя'})
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    # Проверяем монеты
    c.execute("SELECT coins FROM users WHERE id = ?", (session['user_id'],))
    user_coins = c.fetchone()[0]
    
    if user_coins < 50:
        conn.close()
        return jsonify({'success': False, 'error': 'Недостаточно монет'})
    
    # Создаем рыбку
    c.execute('''INSERT INTO fish (user_id, name, fish_image, color, region, x, y) 
                 VALUES (?, ?, ?, ?, ?, ?, ?)''',
              (session['user_id'], name, 'fish1.png', color, region, 
               random.random() * 0.8 + 0.1, random.random() * 0.8 + 0.1))
    
    # Обновляем монеты
    c.execute("UPDATE users SET coins = coins - 50 WHERE id = ?", (session['user_id'],))
    
    # Обновляем сессию
    c.execute("SELECT coins FROM users WHERE id = ?", (session['user_id'],))
    session['coins'] = c.fetchone()[0]
    
    conn.commit()
    conn.close()
    
    # Сохраняем регион в сессии для смены фона
    session['region'] = region
    
    return jsonify({'success': True})

@app.route('/api/delete_fish/<int:fish_id>', methods=['DELETE'])
def delete_fish(fish_id):
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    # Проверяем принадлежность
    c.execute("SELECT user_id FROM fish WHERE id = ?", (fish_id,))
    fish = c.fetchone()
    
    if fish and fish[0] == session['user_id']:
        c.execute("DELETE FROM fish WHERE id = ?", (fish_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    
    conn.close()
    return jsonify({'success': False})

@app.route('/api/get_region')
def get_region():
    if 'user_id' not in session:
        return jsonify({'region': 'европа'})
    return jsonify({'region': session.get('region', 'европа')})

@app.route('/api/region_backgrounds')
def get_region_backgrounds():
    return jsonify(REGION_BACKGROUNDS)

@app.route('/api/send_message', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    data = request.json
    fish_id = data.get('fish_id')
    message = data.get('message', '')[:12]
    
    if not message:
        return jsonify({'success': False, 'error': 'Введите сообщение'})
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    # Проверяем принадлежность рыбки
    c.execute("SELECT user_id FROM fish WHERE id = ?", (fish_id,))
    fish = c.fetchone()
    
    if not fish or fish[0] != session['user_id']:
        conn.close()
        return jsonify({'success': False, 'error': 'Это не ваша рыбка'})
    
    # Проверяем таймер (30 секунд)
    c.execute("SELECT last_message FROM fish WHERE id = ?", (fish_id,))
    result = c.fetchone()
    
    now = datetime.now()
    if result and result[0]:
        last_msg = datetime.fromisoformat(result[0])
        if (now - last_msg).seconds < 30:
            conn.close()
            return jsonify({'success': False, 'error': 'Подождите 30 секунд'})
    
    # Обновляем сообщение
    c.execute("UPDATE fish SET message = ?, last_message = ? WHERE id = ?",
              (message, now.isoformat(), fish_id))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/add_coins', methods=['POST'])
def add_coins():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    c.execute("UPDATE users SET coins = coins + 1 WHERE id = ?", (session['user_id'],))
    c.execute("SELECT coins FROM users WHERE id = ?", (session['user_id'],))
    new_coins = c.fetchone()[0]
    
    conn.commit()
    conn.close()
    
    session['coins'] = new_coins
    return jsonify({'success': True, 'coins': new_coins})

@app.route('/api/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    data = request.json
    about = data.get('about', '')
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("UPDATE users SET about = ? WHERE id = ?", (about, session['user_id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/api/update_username', methods=['POST'])
def update_username():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    data = request.json
    username = data.get('username', '')
    
    if not username:
        return jsonify({'success': False, 'error': 'Введите имя'})
    
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    
    try:
        c.execute("UPDATE users SET username = ? WHERE id = ?", (username, session['user_id']))
        session['username'] = username
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except:
        conn.close()
        return jsonify({'success': False, 'error': 'Имя уже занято'})

@app.route('/api/regions')
def get_regions():
    return jsonify(REGIONS)

# Админ-панель
@app.route('/admin')
def admin_panel():
    if 'user_id' not in session:
        return redirect('/login')
    
    # Проверяем является ли пользователь админом
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    user = c.fetchone()
    conn.close()
    
    # Если это "ОсобаяРыбка" - показываем админку
    if user and user[0] == 'ОсобаяРыбка':
        conn = sqlite3.connect('fish_game.db')
        c = conn.cursor()
        
        # Получаем статистику
        c.execute("SELECT COUNT(*) FROM users")
        total_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM fish")
        total_fish = c.fetchone()[0]
        
        c.execute("SELECT id, username, email, coins, created_at FROM users ORDER BY created_at DESC")
        all_users = c.fetchall()
        
        conn.close()
        
        return render_template('admin.html',
                             total_users=total_users,
                             total_fish=total_fish,
                             all_users=all_users,
                             username=user[0])
    
    return redirect('/')

@app.route('/api/admin/delete_user/<int:user_id>', methods=['DELETE'])
def admin_delete_user(user_id):
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    # Проверяем права админа
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    admin_user = c.fetchone()
    
    if admin_user and admin_user[0] == 'ОсобаяРыбка':
        # Нельзя удалить самого себя
        if user_id != session['user_id']:
            c.execute("DELETE FROM fish WHERE user_id=?", (user_id,))
            c.execute("DELETE FROM users WHERE id=?", (user_id,))
            conn.commit()
            conn.close()
            return jsonify({'success': True})
    
    conn.close()
    return jsonify({'success': False})

# Добавляем недостающие API для админ-панели
@app.route('/api/admin/add_coins_to_all', methods=['POST'])
def admin_add_coins_to_all():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    # Проверяем права админа
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    admin_user = c.fetchone()
    
    if admin_user and admin_user[0] == 'ОсобаяРыбка':
        data = request.json
        amount = data.get('amount', 50)
        
        c.execute("UPDATE users SET coins = coins + ? WHERE username != 'ОсобаяРыбка'", (amount,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    
    conn.close()
    return jsonify({'success': False})

@app.route('/api/admin/reset_messages', methods=['POST'])
def admin_reset_messages():
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    # Проверяем права админа
    conn = sqlite3.connect('fish_game.db')
    c = conn.cursor()
    c.execute("SELECT username FROM users WHERE id=?", (session['user_id'],))
    admin_user = c.fetchone()
    
    if admin_user and admin_user[0] == 'ОсобаяРыбка':
        c.execute("UPDATE fish SET message = '', last_message = NULL")
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    
    conn.close()
    return jsonify({'success': False})

if __name__ == '__main__':
    app.run(debug=True, port=5000)