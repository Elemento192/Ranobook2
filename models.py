# Импортируем необходимые типы данных из SQLAlchemy
from sqlalchemy import Column, Integer, String, Text, Boolean, Date, DateTime, ForeignKey
# Импортируем relationship для связей между таблицами и mapped_column для объявления столбцов
from sqlalchemy.orm import relationship, mapped_column
# Импортируем func для использования SQL функций (например, NOW())
from sqlalchemy.sql import func
# Импортируем Base из нашего модуля database (базовый класс для всех моделей)
from database import Base
# Импортируем date для работы с датами
from datetime import date
# Импортируем Optional для аннотаций типов (необязательные поля)
from typing import Optional

# ============ МОДЕЛЬ ПОЛЬЗОВАТЕЛЯ (USERS) ============

class User(Base):
    """Модель пользователя системы"""
    
    # Имя таблицы в базе данных
    __tablename__ = "users"
    
    # Уникальный идентификатор пользователя, первичный ключ с индексом
    id = mapped_column(Integer, primary_key=True, index=True)
    
    # Имя пользователя (макс. 100 символов, обязательно для заполнения)
    username = mapped_column(String(100), nullable=False)
    
    # Email пользователя (уникальный, макс. 100 символов, обязательно)
    email = mapped_column(String(100), nullable=False, unique=True)
    
    # Пароль пользователя (макс. 100 символов, обязательно)
    password = mapped_column(String(100), nullable=False)
    
    # Флаг администратора (по умолчанию обычный пользователь)
    is_admin = mapped_column(Boolean, default=False)
    
    # Дата и время регистрации (автоматически устанавливается при создании)
    date_joined = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    # Флаг активности пользователя (может быть деактивирован)
    is_active = mapped_column(Boolean, default=True)
    
    # Связь "один ко многим" с таблицей user_books
    # back_populates указывает обратную связь в классе UserBook
    user_books = relationship("UserBook", back_populates="user")

# ============ МОДЕЛЬ КНИГИ (BOOKS) ============

class Book(Base):
    """Модель книги в библиотеке"""
    
    # Имя таблицы в базе данных
    __tablename__ = "books"
    
    # Уникальный идентификатор книги, первичный ключ с индексом
    id = mapped_column(Integer, primary_key=True, index=True)
    
    # Название книги (макс. 200 символов, обязательно)
    title = mapped_column(String(200), nullable=False)
    
    # Автор книги (макс. 100 символов, обязательно)
    author = mapped_column(String(100), nullable=False)
    
    # Жанр книги (макс. 50 символов, может быть NULL)
    genre = mapped_column(String(50), nullable=True)
    
    # Год издания (может быть NULL)
    year = mapped_column(Integer, nullable=True)
    
    # Описание книги (текстовое поле, может быть NULL)
    description = mapped_column(Text, nullable=True)
    
    # Дата добавления книги (по умолчанию сегодняшняя дата)
    date_added = mapped_column(Date, default=date.today)
    
    # Заметки о книге (текстовое поле, может быть NULL)
    notes = mapped_column(Text, nullable=True)
    
    # Содержание книги (текст, может быть NULL)
    content = mapped_column(Text, nullable=True)
    
    # ID пользователя, добавившего книгу (может быть NULL)
    added_by = mapped_column(Integer, nullable=True)
    
    # Имя файла обложки книги (макс. 200 символов, может быть NULL)
    image_filename = mapped_column(String(200), nullable=True)
    
    # Связь "один ко многим" с таблицей user_books
    # back_populates указывает обратную связь в классе UserBook
    user_books = relationship("UserBook", back_populates="book")

# ============ МОДЕЛЬ ПОЛЬЗОВАТЕЛЬСКОЙ КНИГИ (USER_BOOKS) ============

class UserBook(Base):
    """Промежуточная таблица для связи пользователей с книгами и их статусами"""
    
    # Имя таблицы в базе данных
    __tablename__ = "user_books"
    
    # Уникальный идентификатор записи, первичный ключ с индексом
    id = mapped_column(Integer, primary_key=True, index=True)
    
    # ID пользователя (внешний ключ на таблицу users.id)
    user_id = mapped_column(Integer, ForeignKey("users.id"))
    
    # ID книги (внешний ключ на таблицу books.id)
    book_id = mapped_column(Integer, ForeignKey("books.id"))
    
    # Статус чтения (plan_to_read, reading, read)
    read_status = mapped_column(String(20), default="plan_to_read")
    
    # Оценка пользователя (по умолчанию 0, может быть NULL)
    user_rating = mapped_column(Integer, default=0, nullable=True)
    
    # Заметки пользователя о книге (текст, может быть NULL)
    user_notes = mapped_column(Text, nullable=True)
    
    # Дата начала чтения (может быть NULL)
    date_started = mapped_column(Date, nullable=True)
    
    # Дата окончания чтения (может быть NULL)
    date_finished = mapped_column(Date, nullable=True)
    
    # Связь "многие к одному" с пользователем
    user = relationship("User", back_populates="user_books")
    
    # Связь "многие к одному" с книгой
    book = relationship("Book", back_populates="user_books")

# ============ МОДЕЛЬ КОММЕНТАРИЯ (COMMENTS) ============

class Comment(Base):
    """Модель комментариев к книгам"""
    
    # Имя таблицы в базе данных
    __tablename__ = "comments"
    
    # Уникальный идентификатор комментария, первичный ключ с индексом
    id = mapped_column(Integer, primary_key=True, index=True)
    
    # ID книги, к которой относится комментарий
    book_id = mapped_column(Integer)
    
    # ID пользователя, оставившего комментарий
    user_id = mapped_column(Integer)
    
    # Текст комментария
    text = mapped_column(Text)
    
    # Оценка в комментарии (по умолчанию 0)
    rating = mapped_column(Integer, default=0)
    
    # Дата и время создания комментария (автоматически при создании)
    created_at = mapped_column(DateTime(timezone=True), server_default=func.now())