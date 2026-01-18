# Импортируем BaseModel для создания схем и EmailStr для валидации email
from pydantic import BaseModel, EmailStr, ConfigDict
# Импортируем типы для опциональных полей и списков
from typing import Optional, List
# Импортируем модули для работы с датой и временем
from datetime import datetime, date

# ============ СХЕМЫ ПОЛЬЗОВАТЕЛЕЙ ============

class UserBase(BaseModel):
    """Базовая схема пользователя (общие поля)"""
    # Email пользователя с автоматической валидацией формата
    email: EmailStr
    # Имя пользователя (обязательное поле)
    username: str

class UserCreate(UserBase):
    """Схема для создания нового пользователя"""
    # Пароль пользователя (добавляется к базовым полям)
    password: str

class UserLogin(BaseModel):
    """Схема для входа пользователя в систему"""
    # Email для входа
    email: EmailStr
    # Пароль для входа
    password: str

class UserResponse(UserBase):
    """Схема для ответа с информацией о пользователе"""
    # ID пользователя (генерируется базой данных)
    id: int
    # Флаг администратора (True/False)
    is_admin: bool
    # Дата и время регистрации пользователя
    date_joined: datetime
    
    # Конфигурация Pydantic для работы с ORM объектами
    # from_attributes=True позволяет создавать схемы из объектов SQLAlchemy
    model_config = ConfigDict(from_attributes=True)

# ============ СХЕМЫ КНИГ ============

class BookBase(BaseModel):
    """Базовая схема книги (общие поля)"""
    # Название книги (обязательное поле)
    title: str
    # Автор книги (обязательное поле)
    author: str
    # Жанр книги (необязательное поле, по умолчанию None)
    genre: Optional[str] = None
    # Год издания (необязательное поле, по умолчанию None)
    year: Optional[int] = None
    # Описание книги (необязательное поле, по умолчанию None)
    description: Optional[str] = None

class BookCreate(BookBase):
    """Схема для создания новой книги"""
    # Статус чтения (по умолчанию "plan_to_read" - планирую прочитать)
    read_status: str = "plan_to_read"
    # Рейтинг книги (по умолчанию 0)
    rating: int = 0
    # Заметки о книге (необязательное поле, по умолчанию None)
    notes: Optional[str] = None

class BookResponse(BookBase):
    """Схема для ответа с информацией о книге"""
    # ID книги (генерируется базой данных)
    id: int
    # Текущий статус чтения книги
    read_status: str
    # Рейтинг книги
    rating: int
    # Дата добавления книги в библиотеку
    date_added: date
    # Дата прочтения книги (необязательное поле, по умолчанию None)
    date_read: Optional[date] = None
    # ID пользователя, добавившего книгу (необязательное поле, по умолчанию None)
    added_by: Optional[int] = None
    
    # Конфигурация для работы с ORM объектами
    model_config = ConfigDict(from_attributes=True)

class BookUpdate(BaseModel):
    """Схема для обновления информации о книге"""
    # Новый статус чтения (необязательное поле)
    read_status: Optional[str] = None
    # Новый рейтинг (необязательное поле)
    rating: Optional[int] = None
    # Новые заметки (необязательное поле)
    notes: Optional[str] = None

# ============ СХЕМЫ КОММЕНТАРИЕВ ============

class CommentBase(BaseModel):
    """Базовая схема комментария"""
    # Текст комментария (обязательное поле)
    text: str
    # Рейтинг в комментарии (по умолчанию 0)
    rating: int = 0

class CommentCreate(CommentBase):
    """Схема для создания нового комментария"""
    # Наследует все поля от CommentBase, без дополнительных полей
    pass

class CommentResponse(CommentBase):
    """Схема для ответа с информацией о комментарии"""
    # ID комментария (генерируется базой данных)
    id: int
    # ID пользователя, оставившего комментарий
    user_id: int
    # ID книги, к которой оставлен комментарий
    book_id: int
    # Дата и время создания комментария
    created_at: datetime
    # Имя пользователя, оставившего комментарий
    username: str
    
    # Конфигурация для работы с ORM объектами
    model_config = ConfigDict(from_attributes=True)

# ============ СХЕМЫ ДЛЯ ПОИСКА ============

class SearchQuery(BaseModel):
    """Схема для поискового запроса"""
    # Поисковый запрос (обязательное поле)
    query: str

# ============ СХЕМЫ ДЛЯ USERBOOK ============

class UserBookBase(BaseModel):
    """Базовая схема для связи пользователя с книгой"""
    # Статус чтения (по умолчанию "plan_to_read")
    read_status: str = "plan_to_read"
    # Оценка пользователя (по умолчанию 0)
    user_rating: int = 0
    # Заметки пользователя (необязательное поле, по умолчанию None)
    user_notes: Optional[str] = None

class UserBookCreate(UserBookBase):
    """Схема для создания новой связи пользователя с книгой"""
    # Наследует все поля от UserBookBase, без дополнительных полей
    pass

class UserBookResponse(UserBookBase):
    """Схема для ответа с информацией о связи пользователя с книгой"""
    # ID записи (генерируется базой данных)
    id: int
    # ID пользователя
    user_id: int
    # ID книги
    book_id: int
    # Дата начала чтения (необязательное поле, по умолчанию None)
    date_started: Optional[date] = None
    # Дата окончания чтения (необязательное поле, по умолчанию None)
    date_finished: Optional[date] = None
    
    # Конфигурация для работы с ORM объектами
    model_config = ConfigDict(from_attributes=True)