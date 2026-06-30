import sqlite3
from datetime import datetime
from typing import List, Dict, Any
from contextlib import contextmanager


class MessageRepository:
    '''
    Репозиторий сообщений
    '''
    def __init__(self, db_path: str = 'messages.db'):
        '''
        Инициализация репозитория и создание таблицы при необходимости
        '''
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _get_connection(self):
        '''
        Контекстный менеджер для безопасного работы с соединением БД
        '''
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self):
        '''
        Создание таблицы сообщений, если она не существует
        '''
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_user_created
                ON messages(user_id, created_at)
            ''')

    async def add_message(self, user_id: str, role: str, content: str) -> int:
        '''
        Добавляет новое сообщение в историю
        '''
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                (
                    'INSERT INTO messages (user_id, role, content, '
                    'created_at) VALUES (?, ?, ?, ?)'
                ),
                (user_id, role, content, datetime.now().isoformat())
            )
            return cursor.lastrowid

    async def get_last_messages(
        self, user_id: str, limit: int
    ) -> List[Dict[str, Any]]:
        '''
        Получает последние N сообщений пользователя, отсортированные по времени
        '''
        if limit <= 0:
            return []

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                '''
                SELECT role, content, created_at
                FROM messages
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
                ''',
                (user_id, limit)
            )
            rows = cursor.fetchall()

        messages = [
            {
                'role': row['role'],
                'content': row['content'],
                'created_at': row['created_at']
            }
            for row in rows
        ]

        messages.reverse()
        return messages

    async def delete_user_history(self, user_id: str) -> int:
        '''
        Полностью удаляет историю пользователя
        '''
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                'DELETE FROM messages WHERE user_id = ?',
                (user_id,)
            )
            return cursor.rowcount
