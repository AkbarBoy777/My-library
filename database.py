import sqlite3

conn = sqlite3.connect('my_library.db')
cur = conn.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS users (
chat_id INTEGER NOT NULL PRIMARY KEY,
lang_id INTEGER NOT NULL)""")




class Database:
    def __init__(self, db_name):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.cur = self.conn.cursor()

    def get_all_book_id(self):
        self.cur.execute('SELECT book_id FROM books')
        return [book[0] for book in  self.cur.fetchall()]

    def create_user(self, chat_id):
        self.cur.execute("""INSERT INTO users (chat_id) VALUES (?)""", (chat_id,))
        self.conn.commit()

    def update_users(self, chat_id, key, value):
        self.cur.execute(f"UPDATE users SET {key} = ? WHERE chat_id = ? ", (value, chat_id))
        self.conn.commit()

    def update_book(self, book_id, key, value):
        if value is not None:
            self.cur.execute(f"UPDATE books SET {key} = ? WHERE book_id = ?", (value, book_id))
        if value is None:
            self.cur.execute(f"UPDATE books SET {key} = NULL WHERE book_id = ?", (book_id,))
        self.conn.commit()

    def add_book(self, book_name, book_parent_id, author_name):
        self.cur.execute(f"INSERT INTO books (book_name, book_parent_id, author_name) VALUES (?, ?, ?)", (book_name, book_parent_id, author_name,))
        self.conn.commit()

    def remove_book(self, book_name):
        self.cur.execute("DELETE FROM books WHERE book_name = ?", (book_name,))
        self.conn.commit()

    def get_books(self, parent_id=None):
        if parent_id:
            self.cur.execute(f"SELECT * FROM books WHERE book_parent_id = ?", (parent_id,))
        else:
            self.cur.execute('SELECT * FROM books WHERE book_parent_id IS NULL')

        res = dict_fetchall(self.cur)
        return res

    def get_book_info(self, book_id):
        self.cur.execute(f"SELECT * FROM books WHERE book_id = ?", (book_id,))
        res = dict_fetchone(self.cur)
        return res

    def get_user_by_chat_id(self, chat_id):
        self.cur.execute(f"SELECT * FROM users WHERE chat_id = ?", (chat_id,))
        user = dict_fetchone(self.cur)
        return user

    def get_last_book_id(self):
        self.cur.execute('SELECT MAX(book_id) FROM books')
        return self.cur.fetchone()[0]

def dict_fetchone(cursor):
    row = cursor.fetchone()
    if row is None:
        return False
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))

def dict_fetchall(cursor):
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]