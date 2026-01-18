# ============ ИМПОРТ НЕОБХОДИМЫХ БИБЛИОТЕК ============

# Импортируем компоненты FastAPI для работы с зависимостями и HTTP исключениями
from fastapi import Depends, HTTPException, status
# Импортируем систему безопасности HTTP Bearer для JWT токенов
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# Импортируем Session для работы с базой данных через SQLAlchemy
from sqlalchemy.orm import Session
# Импортируем JWTError для обработки ошибок JWT и jwt для работы с токенами
from jose import JWTError, jwt
# Импортируем CryptContext для хэширования паролей
from passlib.context import CryptContext
# Импортируем модули для работы с датой и временем
from datetime import datetime, timedelta, timezone
# Импортируем Optional для опциональных параметров
from typing import Optional
# Импортируем наши модели и функцию подключения к базе данных
import models
from database import get_db

# ============ КОНФИГУРАЦИЯ СИСТЕМЫ БЕЗОПАСНОСТИ ============

# Секретный ключ для подписи JWT токенов
# ВАЖНО: В реальном приложении нужно использовать более сложный ключ
# и хранить его в переменных окружения, а не в коде
SECRET_KEY = "your-secret-key-change-in-production"

# Алгоритм шифрования для JWT токенов
# HS256 - HMAC с SHA-256, один из самых распространенных алгоритмов
ALGORITHM = "HS256"

# Время жизни access токена в минутах
# 30 минут - стандартное время для access токенов
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Создаем экземпляр HTTPBearer для работы с Bearer токенами в заголовках Authorization
# Этот объект будет автоматически извлекать токены из запросов
security = HTTPBearer()

# Создаем контекст для хэширования паролей
# schemes=["bcrypt"] - используем алгоритм bcrypt для хэширования
# deprecated="auto" - автоматически определяет устаревшие алгоритмы
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ============ ФУНКЦИИ ДЛЯ РАБОТЫ С ПАРОЛЯМИ ============

def verify_password(plain_password, hashed_password):
    """
    Проверяет соответствие обычного пароля его хэшу
    
    Аргументы:
        plain_password (str): Обычный текст пароля, введенный пользователем
        hashed_password (str): Хэшированный пароль, хранящийся в базе данных
    
    Возвращает:
        bool: True если пароль верный, False если неверный
    """
    # Используем метод verify контекста pwd_context для проверки пароля
    # Метод сравнивает обычный пароль с хэшем и возвращает True/False
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    """
    Создает хэш пароля для безопасного хранения в базе данных
    
    Аргументы:
        password (str): Обычный текст пароля
    
    Возвращает:
        str: Хэшированная версия пароля
    """
    # Используем метод hash контекста pwd_context для создания хэша
    # bcrypt автоматически добавляет соль (salt) для защиты от rainbow-атак
    return pwd_context.hash(password)

# ============ ФУНКЦИИ ДЛЯ РАБОТЫ С JWT ТОКЕНАМИ ============

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Создает JWT access токен для аутентификации пользователя
    
    Аргументы:
        data (dict): Данные для включения в токен (обычно user_id)
        expires_delta (Optional[timedelta]): Время жизни токена,
            если не указано, используется значение по умолчанию
    
    Возвращает:
        str: Закодированный JWT токен
    """
    # Создаем копию переданных данных, чтобы не изменять оригинал
    to_encode = data.copy()
    
    # Определяем время истечения токена
    if expires_delta:
        # Если передан expires_delta, используем его
        # datetime.now(timezone.utc) - текущее время в UTC
        # + expires_delta - добавляем переданное время
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Если expires_delta не передан, используем значение по умолчанию
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # Добавляем поле exp (expiration) с временем истечения в данные токена
    # Это стандартное поле JWT, которое будет проверяться автоматически
    to_encode.update({"exp": expire})
    
    # Кодируем данные в JWT токен
    # jwt.encode() принимает:
    #   to_encode - данные для кодирования
    #   SECRET_KEY - секретный ключ для подписи
    #   algorithm=ALGORITHM - алгоритм шифрования
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    
    # Возвращаем закодированный токен
    return encoded_jwt

# ============ ФУНКЦИИ АУТЕНТИФИКАЦИИ ПОЛЬЗОВАТЕЛЕЙ ============

def authenticate_user(db: Session, email: str, password: str):
    """
    Проверяет email и пароль пользователя
    
    Аргументы:
        db (Session): Сессия базы данных
        email (str): Email пользователя
        password (str): Пароль пользователя
    
    Возвращает:
        models.User or False: Объект пользователя если аутентификация успешна,
                              False если неуспешна
    """
    # Ищем пользователя в базе данных по email
    # .first() возвращает первого найденного пользователя или None
    user = db.query(models.User).filter(models.User.email == email).first()
    
    # Если пользователь не найден
    if not user:
        return False
    
    # Проверяем пароль
    # verify_password сравнивает введенный пароль с хэшем из базы данных
    if not verify_password(password, user.hashed_password):
        return False
    
    # Если все проверки пройдены, возвращаем объект пользователя
    return user

# ============ ФУНКЦИИ ПОЛУЧЕНИЯ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ ============

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Получает текущего пользователя из JWT токена
    
    Аргументы:
        credentials (HTTPAuthorizationCredentials): Авторизационные данные
            из заголовка Authorization (Bearer токен)
        db (Session): Сессия базы данных
    
    Возвращает:
        models.User: Объект пользователя
    
    Выбрасывает:
        HTTPException: Если токен невалиден или пользователь не найден
    """
    # Создаем стандартное исключение для невалидных учетных данных
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,  # HTTP 401 Unauthorized
        detail="Could not validate credentials",   # Сообщение об ошибке
        headers={"WWW-Authenticate": "Bearer"},    # Заголовок для клиента
    )
    
    try:
        # Извлекаем токен из credentials
        # credentials.credentials содержит сам токен (часть после "Bearer ")
        token = credentials.credentials
        
        # Декодируем и проверяем JWT токен
        # jwt.decode() проверяет:
        #   - подпись токена (используя SECRET_KEY)
        #   - время истечения (поле exp)
        #   - другие стандартные claims если есть
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Извлекаем идентификатор пользователя из payload
        # "sub" (subject) - стандартное поле JWT для идентификатора субъекта
        user_id_str = payload.get("sub")
        
        # Если поле "sub" отсутствует или равно None
        if user_id_str is None:
            raise credentials_exception
        
        # Пытаемся преобразовать user_id из строки в число
        try:
            user_id = int(user_id_str)
        except (ValueError, TypeError):
            # Если не удалось преобразовать в число
            raise credentials_exception
            
    except JWTError:
        # Если произошла ошибка JWT (невалидная подпись, истек срок и т.д.)
        raise credentials_exception
    
    # Ищем пользователя в базе данных по ID
    user = db.query(models.User).filter(models.User.id == user_id).first()
    
    # Если пользователь не найден
    if user is None:
        raise credentials_exception
    
    # Возвращаем найденного пользователя
    return user

# ============ ФУНКЦИИ ПРОВЕРКИ СТАТУСА ПОЛЬЗОВАТЕЛЯ ============

def get_current_active_user(current_user: models.User = Depends(get_current_user)):
    """
    Проверяет, активен ли текущий пользователь
    
    Аргументы:
        current_user (models.User): Текущий пользователь,
            полученный через зависимость get_current_user
    
    Возвращает:
        models.User: Объект пользователя если он активен
    
    Выбрасывает:
        HTTPException: Если пользователь неактивен
    """
    # Проверяем флаг is_active у пользователя
    if not current_user.is_active:
        # Если пользователь неактивен, выбрасываем исключение
        raise HTTPException(
            status_code=400,            # HTTP 400 Bad Request
            detail="Inactive user"      # Сообщение об ошибке
        )
    
    # Возвращаем пользователя если он активен
    return current_user

# ============ ФУНКЦИИ ПРОВЕРКИ ПРАВ ДОСТУПА ============

def require_admin(current_user: models.User = Depends(get_current_active_user)):
    """
    Проверяет, является ли пользователь администратором
    
    Аргументы:
        current_user (models.User): Текущий пользователь,
            должен быть активным (проверяется через get_current_active_user)
    
    Возвращает:
        models.User: Объект пользователя если он администратор
    
    Выбрасывает:
        HTTPException: Если пользователь не администратор
    """
    # Проверяем флаг is_admin у пользователя
    if not current_user.is_admin:
        # Если пользователь не администратор, выбрасываем исключение
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,  # HTTP 403 Forbidden
            detail="Not enough permissions"         # Сообщение об ошибке
        )
    
    # Возвращаем пользователя если он администратор
    return current_user

def require_user(current_user: models.User = Depends(get_current_active_user)):
    """
    Просто возвращает текущего активного пользователя
    
    Аргументы:
        current_user (models.User): Текущий пользователь
    
    Возвращает:
        models.User: Объект пользователя
    """
    # Эта функция просто возвращает пользователя
    # Может использоваться для явного указания, что маршрут требует аутентификации
    return current_user