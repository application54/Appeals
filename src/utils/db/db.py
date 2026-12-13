import sqlite3
import hashlib
from src import config

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class Database:
    def __init__(self, db_path=config.DATABASE):
        self.db_path = db_path
        self.init_db()
        self.ensure_admin_exists()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    login TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('admin', 'manager'))
                )
            ''')
            cur.execute('''
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    client_name TEXT NOT NULL,
                    client_contact TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new', 'taken')),
                    manager_id INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(manager_id) REFERENCES users(id)
                )
            ''')
            conn.commit()

    def hash_password(self, password):
        return hash_password(password)

    def create_user(self, login, password, name):
        hashed = hash_password(password)
        with self.connect() as conn:
            cur = conn.cursor()
            try:
                cur.execute(
                    'INSERT INTO users (login, password, name, role) VALUES (?, ?, ?, ?)',
                    (login, hashed, name, 'manager')
                )
                conn.commit()
                return cur.lastrowid
            except sqlite3.IntegrityError:
                return None

    def get_user_by_login(self, login):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT * FROM users WHERE login = ?', (login,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_user_by_id(self, user_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT id, login, name, role FROM users WHERE id = ?', (user_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_all_users(self):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT id, login, name, role FROM users')
            rows = cur.fetchall()
            return [dict(row) for row in rows]

    def delete_user(self, user_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT role FROM users WHERE id = ?', (user_id,))
            row = cur.fetchone()
            if not row or row['role'] == 'admin':
                return False
            cur.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            return cur.rowcount > 0

    def update_password(self, user_id, new_password):
        hashed = hash_password(new_password)
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('UPDATE users SET password = ? WHERE id = ?', (hashed, user_id))
            conn.commit()
            return cur.rowcount > 0

    def update_user(self, user_id, name=None):
        if name is None:
            return True
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('UPDATE users SET name = ? WHERE id = ?', (name, user_id))
            conn.commit()
            return cur.rowcount > 0

    def ensure_admin_exists(self, login='admin', password='admin', name='Admin'):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT COUNT(*) FROM users')
            count = cur.fetchone()[0]
            if count == 0:
                hashed = hash_password(password)
                cur.execute(
                    'INSERT INTO users (login, password, name, role) VALUES (?, ?, ?, ?)',
                    (login, hashed, name, 'admin')
                )
                conn.commit()

    def add_application(self, client_name, client_contact, description=''):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                'INSERT INTO applications (client_name, client_contact, description) VALUES (?, ?, ?)',
                (client_name, client_contact, description)
            )
            conn.commit()
            return cur.lastrowid

    def get_application_by_id(self, app_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('SELECT * FROM applications WHERE id = ?', (app_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def get_applications(self, status=None, manager_id=None, only_new=False):
        with self.connect() as conn:
            cur = conn.cursor()
            query = 'SELECT * FROM applications'
            conditions = []
            params = []
            if only_new:
                conditions.append('status = "new" AND manager_id IS NULL')
            else:
                if status:
                    conditions.append('status = ?')
                    params.append(status)
                if manager_id is not None:
                    conditions.append('manager_id = ?')
                    params.append(manager_id)
            if conditions:
                query += ' WHERE ' + ' AND '.join(conditions)
            query += ' ORDER BY created_at DESC'
            cur.execute(query, params)
            rows = cur.fetchall()
            return [dict(row) for row in rows]

    def take_application(self, app_id, manager_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                'UPDATE applications SET status = "taken", manager_id = ? '
                'WHERE id = ? AND status = "new" AND manager_id IS NULL',
                (manager_id, app_id)
            )
            conn.commit()
            return cur.rowcount > 0

    def release_application(self, app_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute(
                'UPDATE applications SET status = "new", manager_id = NULL '
                'WHERE id = ? AND status = "taken"',
                (app_id,)
            )
            conn.commit()
            return cur.rowcount > 0

    def delete_application(self, app_id):
        with self.connect() as conn:
            cur = conn.cursor()
            cur.execute('DELETE FROM applications WHERE id = ?', (app_id,))
            conn.commit()
            return cur.rowcount > 0

    def get_applications_by_manager(self, manager_id):
        return self.get_applications(manager_id=manager_id)
