from app.db.base import Base
from datetime import datetime
from typing import List
from sqlalchemy import ForeignKey, Integer, String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship


class User(Base):
    '''
    Модель пользователя(таблица 'users')
    '''
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        String(50), nullable=False, default='user')
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False)
    messages: Mapped[List['ChatMessage']] = relationship(
        'ChatMessage',
        back_populates='user',
        cascade='all, delete-orphan'
    )

    def __repr__(self) -> str:
        return f'<User(id={self.id}, email={self.email})>'


class ChatMessage(Base):
    '''
    Модель сообщений чата(таблица 'chat_messages')
    '''
    __tablename__ = 'chat_messages'
    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False)
    user: Mapped['User'] = relationship('User', back_populates='messages')

    def __repr__(self) -> str:
        return f'<ChatMessage(id={self.id}, user_id={self.user_id})>'
