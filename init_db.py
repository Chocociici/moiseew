import sqlite3
import os

# Удаляем старую базу если есть
if os.path.exists('fish_game.db'):
    os.remove('fish_game.db')

conn = sqlite3.connect('fish_game.db')
c = conn.cursor()

# Создаем таблицы
c.execute('''CREATE TABLE users
             (id INTEGER PRIMARY KEY,
              username TEXT UNIQUE,
              email TEXT UNIQUE,
              password TEXT,
              coins INTEGER DEFAULT 100,
              about TEXT DEFAULT '',
              avatar TEXT DEFAULT 'default',
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')

c.execute('''CREATE TABLE fish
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

# Добавляем тестового пользователя
c.execute("INSERT INTO users (username, email, password, coins) VALUES ('ОсобаяРыбка', 'user@test.com', 'user123', 500)")

print("База данных создана!")
print("Тестовый пользователь:")
print("Email: user@test.com")
print("Пароль: user123")

conn.commit()
conn.close()
# Добавляем тестового пользователя если нет
c.execute("SELECT COUNT(*) FROM users WHERE email='user@test.com'")
if c.fetchone()[0] == 0:
    c.execute("INSERT INTO users (username, email, password, coins) VALUES ('ОсобаяРыбка', 'user@test.com', 'user123', 500)")