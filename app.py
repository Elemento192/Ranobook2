# ============ ИМПОРТ ВСЕХ НЕОБХОДИМЫХ БИБЛИОТЕК ============

# Импортируем основные компоненты FastAPI
from fastapi import FastAPI, Request, Depends, Form, status, UploadFile, File
# Импортируем Jinja2 для работы с HTML шаблонами
from fastapi.templating import Jinja2Templates
# Импортируем StaticFiles для обслуживания CSS, JS, изображений
from fastapi.staticfiles import StaticFiles
# Импортируем типы HTTP ответов
from fastapi.responses import HTMLResponse, RedirectResponse

# Импортируем SQLAlchemy для работы с базой данных
from sqlalchemy.orm import Session  # Для сессий базы данных
from sqlalchemy import text, or_    # Для SQL запросов и оператора OR
from typing import Optional          # Для опциональных параметров
from datetime import date            # Для работы с датами

# Импортируем системные библиотеки
import os        # Для работы с файловой системой
import shutil    # Для копирования и удаления файлов
import time      # Для генерации временных меток
from pathlib import Path  # Для современной работы с путями файлов

# Импортируем наши собственные модули
import models    # Модели базы данных (таблицы)
from database import engine, get_db, SessionLocal  # Настройки подключения к БД

# Импортируем библиотеки для логирования и отладки
import logging
import traceback  # Для вывода полной информации об ошибках

# ============ НАСТРОЙКА СИСТЕМЫ ЛОГИРОВАНИЯ ============

# Настраиваем базовую конфигурацию логирования
# level=logging.INFO означает, что будут выводиться сообщения уровня INFO и выше
logging.basicConfig(level=logging.INFO)
# Создаем логгер с именем текущего модуля (__name__)
logger = logging.getLogger(__name__)

# ============ ФУНКЦИЯ ДЛЯ МИГРАЦИИ БАЗЫ ДАННЫХ ============

def run_migration():
    """Выполняет миграцию базы данных - создает таблицу user_books если ее нет"""
    try:
        # Создаем новую сессию для работы с базой данных
        db = SessionLocal()
        
        # Выполняем SQL запрос для создания таблицы user_books
        # IF NOT EXISTS гарантирует, что таблица создастся только если ее еще нет
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS user_books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,        # Уникальный идентификатор записи
                user_id INTEGER,                             # Ссылка на пользователя
                book_id INTEGER,                             # Ссылка на книгу
                read_status VARCHAR(20) DEFAULT 'plan_to_read', # Статус чтения по умолчанию
                user_rating INTEGER DEFAULT 0,               # Рейтинг по умолчанию 0
                user_notes TEXT,                             # Текстовые заметки пользователя
                date_started DATE,                           # Дата начала чтения
                date_finished DATE,                          # Дата окончания чтения
                FOREIGN KEY (user_id) REFERENCES users (id), # Внешний ключ на таблицу users
                FOREIGN KEY (book_id) REFERENCES books (id)  # Внешний ключ на таблицу books
            )
        """))
        
        # Сохраняем изменения в базе данных
        db.commit()
        # Записываем информационное сообщение в лог
        logger.info("✅ Таблица user_books создана/проверена")
        
        # Закрываем соединение с базой данных
        db.close()
    except Exception as e:
        # Если произошла ошибка, записываем ее в лог
        logger.error(f"❌ Ошибка при миграции базы данных: {e}")

# ============ ФУНКЦИЯ ИНИЦИАЛИЗАЦИИ БАЗЫ ДАННЫХ ============

def init_database():
    """Инициализация базы данных - создает таблицы и администратора по умолчанию"""
    try:
        # Создаем все таблицы из определений моделей models.Base
        # bind=engine указывает, к какой базе данных подключаться
        models.Base.metadata.create_all(bind=engine)
        # Логируем успешное создание таблиц
        logger.info("✅ Таблицы базы данных созданы/проверены")
        
        # Список папок, которые необходимы для работы приложения
        folders = [
            "static/img/book_covers",  # Для хранения изображений книг в статике
            "uploads/book_covers"      # Для временного хранения загруженных изображений
        ]
        
        # Для каждой папки в списке
        for folder in folders:
            # Создаем объект Path для работы с путем
            # mkdir создает директорию
            # parents=True создает все родительские директории при необходимости
            # exist_ok=True не вызывает ошибку, если директория уже существует
            Path(folder).mkdir(parents=True, exist_ok=True)
            # Логируем создание/проверку каждой папки
            logger.info(f"✅ Папка {folder} создана/проверена")
        
        # Вызываем функцию создания администратора по умолчанию
        create_default_admin()
        
        # Вызываем функцию миграции для обновления структуры БД
        run_migration()
        
    except Exception as e:
        # Логируем ошибку инициализации
        logger.error(f"❌ Ошибка при инициализации базы данных: {e}")

# ============ ФУНКЦИЯ СОЗДАНИЯ АДМИНИСТРАТОРА ПО УМОЛЧАНИЮ ============

def create_default_admin():
    """Создает администратора по умолчанию, если его еще нет"""
    # Открываем сессию для работы с базой данных
    db = SessionLocal()
    try:
        # Email администратора по умолчанию
        admin_email = "admin@library.com"
        
        # Выполняем запрос к базе данных для поиска существующего администратора
        # .filter() фильтрует записи по условию
        # .first() возвращает первую найденную запись или None
        existing_admin = db.query(models.User).filter(
            models.User.email == admin_email
        ).first()
        
        # Если администратор не найден (existing_admin равен None)
        if not existing_admin:
            # Создаем новый объект пользователя с правами администратора
            admin = models.User(
                email=admin_email,                # Email адрес
                username="Администратор",         # Имя пользователя
                password="admin123",              # Пароль по умолчанию (следует изменить!)
                is_admin=True,                    # Флаг администратора
                is_active=True                    # Активен ли пользователь
            )
            
            # Добавляем объект в текущую сессию
            db.add(admin)
            # Сохраняем изменения в базе данных
            db.commit()
            
            # Выводим информацию о созданном администраторе
            logger.info("✅ Администратор создан:")
            logger.info(f"   Email: {admin_email}")
            logger.info(f"   Пароль: admin123")
            logger.info("⚠️  Измените пароль после первого входа в систему!")
            return True  # Возвращаем True при успешном создании
        else:
            # Если администратор уже существует
            logger.info("ℹ️  Администратор уже существует")
            return False  # Возвращаем False, так как создание не потребовалось
            
    except Exception as e:
        # В случае ошибки логируем ее
        logger.error(f"❌ Ошибка при создании администратора: {e}")
        # Откатываем все изменения в текущей сессии
        db.rollback()
        return False  # Возвращаем False при ошибке
    finally:
        # Блок finally выполняется всегда, даже если было исключение
        # Закрываем соединение с базой данных
        db.close()

# ============ ВЫЗОВ ИНИЦИАЛИЗАЦИИ ПРИ ЗАПУСКЕ МОДУЛЯ ============

# Выводим сообщение о начале инициализации
print("🚀 Инициализация базы данных...")
# Вызываем функцию инициализации базы данных
init_database()
# Выводим сообщение об окончании инициализации
print("✅ Инициализация завершена")

# ============ СОЗДАНИЕ ЭКЗЕМПЛЯРА FASTAPI ПРИЛОЖЕНИЯ ============

# Создаем экземпляр приложения FastAPI
# title="Book Library" будет отображаться в документации Swagger/ReDoc
app = FastAPI(title="Book Library")

# ============ НАСТРОЙКА СИСТЕМЫ ШАБЛОНОВ ============

# Инициализируем Jinja2 шаблонизатор
# directory="templates" указывает папку, где хранятся HTML шаблоны
templates = Jinja2Templates(directory="templates")

# ============ НАСТРОЙКА СТАТИЧЕСКИХ ФАЙЛОВ ============

# Монтируем папку со статическими файлами
# "/static" - URL префикс, по которому будут доступны статические файлы
# StaticFiles(directory="static") - папка на диске, где хранятся статические файлы
# name="static" - внутреннее имя для ссылок
app.mount("/static", StaticFiles(directory="static"), name="static")

# ============ СОЗДАНИЕ НЕОБХОДИМЫХ ДИРЕКТОРИЙ ============

# Создаем объект Path для папки загрузок изображений
UPLOAD_DIR = Path("uploads/book_covers")
# Создаем папку, если она не существует
# parents=True - создает родительские папки если нужно
# exist_ok=True - не вызывает ошибку если папка уже существует
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Создаем объект Path для папки статических изображений
STATIC_IMG_DIR = Path("static/img/book_covers")
# Создаем папку для статических изображений
STATIC_IMG_DIR.mkdir(parents=True, exist_ok=True)

# ============ ФУНКЦИЯ СОХРАНЕНИЯ ЗАГРУЖЕННЫХ ФАЙЛОВ ============

def save_upload_file_simple(upload_file: UploadFile, book_id, max_size_mb: int = 2) -> str:
    """Простая функция сохранения файла без оптимизации"""
    try:
        # Проверяем, можно ли преобразовать book_id в целое число
        if hasattr(book_id, '__int__'):
            # Если можно, преобразуем в int, затем в str
            book_id_str = str(int(book_id))
        else:
            # Если нельзя, просто преобразуем в строку
            book_id_str = str(book_id)
        
        # Генерируем временную метку в виде строки
        # time.time() возвращает время в секундах с начала эпохи
        # int() преобразует в целое число
        timestamp = str(int(time.time()))
        
        # Определяем расширение файла
        # Проверяем, есть ли имя файла и содержит ли оно точку
        if upload_file.filename and '.' in upload_file.filename:
            # Берем часть после последней точки и приводим к нижнему регистру
            ext = upload_file.filename.split('.')[-1].lower()
            # Проверяем, что расширение поддерживается
            if ext not in ['jpg', 'jpeg', 'png', 'gif']:
                # Если не поддерживается, используем jpg по умолчанию
                ext = 'jpg'
        else:
            # Если нет расширения, используем jpg по умолчанию
            ext = 'jpg'
        
        # Формируем имя файла: book_<id>_<timestamp>.<расширение>
        filename = f"book_{book_id_str}_{timestamp}.{ext}"
        
        # Читаем содержимое файла целиком в память
        contents = upload_file.file.read()
        
        # Проверяем размер файла (в байтах)
        # max_size_mb * 1024 * 1024 преобразует мегабайты в байты
        if len(contents) > max_size_mb * 1024 * 1024:
            # Если файл слишком большой, выводим предупреждение
            print(f"⚠️ Файл слишком большой: {len(contents)//1024}KB (макс. {max_size_mb}MB)")
            return ""  # Возвращаем пустую строку вместо имени файла
        
        # Формируем полный путь для сохранения в папке загрузок
        upload_path = UPLOAD_DIR / filename
        # Открываем файл для записи в бинарном режиме
        with open(upload_path, "wb") as buffer:
            # Записываем содержимое в файл
            buffer.write(contents)
        
        # Формируем полный путь для копии в статической папке
        static_path = STATIC_IMG_DIR / filename
        # Копируем файл из папки загрузок в статическую папку
        shutil.copy(upload_path, static_path)
        
        # Выводим информацию о сохраненном файле
        print(f"✅ Изображение сохранено: {filename} ({len(contents)//1024}KB)")
        # Возвращаем имя сохраненного файла
        return filename
        
    except Exception as e:
        # Если произошла ошибка, выводим ее
        print(f"❌ Ошибка сохранения файла: {e}")
        # Возвращаем пустую строку
        return ""

# ============ ФУНКЦИЯ ПОЛУЧЕНИЯ URL ИЗОБРАЖЕНИЯ КНИГИ ============

def get_book_image_url(book) -> str:
    """Возвращает URL изображения книги или заглушку"""
    try:
        # Проверяем, есть ли у объекта book атрибут image_filename
        # и не пустое ли его значение
        if hasattr(book, 'image_filename') and book.image_filename:
            # Формируем полный путь к файлу изображения
            image_path = STATIC_IMG_DIR / book.image_filename
            # Проверяем, существует ли файл на диске
            if image_path.exists():
                # Если файл существует, возвращаем URL для доступа через веб
                return f"/static/img/book_covers/{book.image_filename}"
    except:
        # Если произошла любая ошибка, просто пропускаем ее
        pass
    # Если изображения нет или произошла ошибка, возвращаем URL заглушки
    return "/static/img/default_cover.jpg"

# ============ ФУНКЦИЯ ПОЛУЧЕНИЯ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ ============

def get_current_user(request: Request, db: Session = Depends(get_db)):
    """Получает текущего пользователя из сессии"""
    try:
        # Получаем значение cookie с именем "user_id" из запроса
        user_id = request.cookies.get("user_id")
        # Если cookie существует (не None)
        if user_id:
            # Ищем пользователя в базе данных по ID
            # int(user_id) преобразует строку в число
            # .first() возвращает первого найденного пользователя или None
            user = db.query(models.User).filter(models.User.id == int(user_id)).first()
            # Возвращаем найденного пользователя
            return user
    except Exception as e:
        # Если произошла ошибка (например, user_id не число), выводим ее
        print(f"Ошибка при получении пользователя: {e}")
    # Если пользователь не найден или произошла ошибка, возвращаем None
    return None

# ============ МАРШРУТ ГЛАВНОЙ СТРАНИЦЫ ============

# Декоратор @app.get определяет обработчик GET запросов по указанному пути
@app.get("/", response_class=HTMLResponse)
# async определяет асинхронную функцию (может работать с I/O операциями без блокировки)
async def home(request: Request, db: Session = Depends(get_db)):
    # request - объект HTTP запроса
    # db: Session = Depends(get_db) - автоматически создает сессию БД
    
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    
    # Возвращаем HTML страницу, сгенерированную из шаблона
    # "index.html" - имя файла шаблона
    # {"request": request, "user": user} - контекст, передаваемый в шаблон
    return templates.TemplateResponse("index.html", {"request": request, "user": user})

# ============ МАРШРУТЫ РЕГИСТРАЦИИ ============

# GET запрос для отображения формы регистрации
@app.get("/register", response_class=HTMLResponse)
async def register_form(request: Request):
    # Просто отображаем шаблон формы регистрации
    return templates.TemplateResponse("register.html", {"request": request})

# POST запрос для обработки данных формы регистрации
@app.post("/register")
async def register(
    # Извлекаем данные из формы (Form(...) означает обязательное поле)
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Проверяем, совпадают ли пароли
    if password != confirm_password:
        # Если нет, делаем редирект с сообщением об ошибке
        # status.HTTP_303_SEE_OTHER - код HTTP 303 (See Other)
        return RedirectResponse(url="/register?error=Пароли не совпадают", status_code=status.HTTP_303_SEE_OTHER)
    
    # Проверяем, не зарегистрирован ли уже пользователь с таким email
    existing_user = db.query(models.User).filter(models.User.email == email).first()
    if existing_user:
        # Если пользователь существует, делаем редирект с ошибкой
        return RedirectResponse(url="/register?error=Пользователь с таким email уже существует", status_code=status.HTTP_303_SEE_OTHER)
    
    # Создаем нового пользователя
    user = models.User(
        username=username,    # Имя пользователя
        email=email,          # Email
        password=password,    # Пароль (в реальном приложении нужно хэшировать!)
        is_admin=False,       # Не администратор
        is_active=True        # Активный пользователь
    )
    
    # Добавляем пользователя в сессию БД
    db.add(user)
    # Сохраняем изменения в БД
    db.commit()
    
    # Создаем объект ответа с редиректом на главную страницу
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    # Устанавливаем cookie с ID пользователя для поддержания сессии
    response.set_cookie(key="user_id", value=str(user.id))
    # Возвращаем ответ
    return response

# ============ МАРШРУТЫ АВТОРИЗАЦИИ ============

# GET запрос для отображения формы входа
@app.get("/login", response_class=HTMLResponse)
async def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# POST запрос для обработки данных формы входа
@app.post("/login")
async def login(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Ищем пользователя с указанным email и паролем
    user = db.query(models.User).filter(
        models.User.email == email,      # Проверяем email
        models.User.password == password  # Проверяем пароль
    ).first()  # Берем первого найденного
    
    # Если пользователь не найден (user равен None)
    if not user:
        # Делаем редирект с сообщением об ошибке
        return RedirectResponse(url="/login?error=Неверный email или пароль", status_code=status.HTTP_303_SEE_OTHER)
    
    # Создаем ответ с редиректом на главную страницу
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    # Устанавливаем cookie с ID пользователя
    response.set_cookie(key="user_id", value=str(user.id))
    # Возвращаем ответ
    return response

# ============ МАРШРУТ ВЫХОДА ИЗ СИСТЕМЫ ============

@app.get("/logout")
async def logout():
    # Создаем ответ с редиректом на главную страницу
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    # Удаляем cookie с ID пользователя
    response.delete_cookie(key="user_id")
    # Возвращаем ответ
    return response

# ============ МАРШРУТ КАТАЛОГА КНИГ ============

@app.get("/books", response_class=HTMLResponse)
async def list_books(
    request: Request, 
    db: Session = Depends(get_db),
    q: Optional[str] = None,      # Параметр поиска из URL (?q=...)
    filter: Optional[str] = None  # Параметр фильтра из URL (?filter=...)
):
    """Основной маршрут для отображения каталога книг"""
    try:
        # Получаем текущего пользователя
        user = get_current_user(request, db)
        
        # Начинаем строить запрос к таблице книг
        books_query = db.query(models.Book)
        
        # Если есть поисковый запрос (q не None и не пустая строка)
        if q:
            # Формируем шаблон для поиска с подстановочными символами %
            search_term = f"%{q}%"
            # Фильтруем книги по названию, автору или жанру
            # or_() создает условие ИЛИ между несколькими условиями
            # ilike() выполняет поиск без учета регистра
            books_query = books_query.filter(
                or_(
                    models.Book.title.ilike(search_term),
                    models.Book.author.ilike(search_term),
                    models.Book.genre.ilike(search_term)
                )
            )
        
        # Выполняем запрос, сортируем по названию, получаем все результаты
        books = books_query.order_by(models.Book.title).all()
        
        # Создаем пустой список для книг со статусами
        books_with_status = []
        # Создаем пустой словарь для отображения book_id -> user_book
        user_books_map = {}
        
        # Если пользователь авторизован
        if user:
            # Получаем все записи UserBook для текущего пользователя
            user_books = db.query(models.UserBook).filter(
                models.UserBook.user_id == user.id
            ).all()
            
            # Создаем словарь, где ключ - ID книги, значение - объект UserBook
            # {book_id: user_book} для быстрого поиска
            user_books_map = {ub.book_id: ub for ub in user_books}
        
        # Проходим по всем книгам из БД
        for book in books:
            # Создаем словарь с информацией о книге
            book_dict = {
                'id': book.id,                    # ID книги
                'title': book.title,              # Название
                'author': book.author,            # Автор
                'genre': book.genre,              # Жанр
                'year': book.year,                # Год издания
                'description': book.description,  # Описание
                'notes': book.notes,              # Заметки
                'content': book.content,          # Содержание
                'image_filename': book.image_filename,  # Имя файла изображения
                'date_added': book.date_added,    # Дата добавления
                'added_by': book.added_by,        # Кто добавил
                'image_url': get_book_image_url(book),  # URL изображения
            }
            
            # Получаем статус книги для текущего пользователя из словаря
            user_book = user_books_map.get(book.id)
            if user_book:
                # Если запись UserBook существует, берем статус из нее
                book_dict['user_status'] = user_book.read_status
            else:
                # Если нет, статус None
                book_dict['user_status'] = None
            
            # Применяем фильтр (если он указан)
            include_book = True  # По умолчанию включаем книгу в результат
            if filter and filter != 'all':
                if filter == 'read':
                    # Фильтр "прочитанные": только книги со статусом 'read'
                    include_book = book_dict.get('user_status') == 'read'
                elif filter == 'reading':
                    # Фильтр "читаю сейчас": только книги со статусом 'reading'
                    include_book = book_dict.get('user_status') == 'reading'
                elif filter == 'planned':
                    # Фильтр "планирую": только книги со статусом 'plan_to_read'
                    include_book = book_dict.get('user_status') == 'plan_to_read'
                elif filter == 'not_added':
                    # Фильтр "не добавленные": только книги без статуса
                    include_book = book_dict.get('user_status') is None
            
            # Если книга прошла фильтр, добавляем ее в итоговый список
            if include_book:
                books_with_status.append(book_dict)
        
        # Возвращаем HTML страницу с каталогом книг
        return templates.TemplateResponse(
            "books.html",  # Имя шаблона
            {
                "request": request,                 # Объект запроса
                "books": books_with_status,         # Список книг со статусами
                "user": user,                       # Текущий пользователь
                "search_query": q or '',            # Поисковый запрос (или пустая строка)
                "current_filter": filter or 'all',  # Текущий фильтр (или 'all')
            }
        )
        
    except Exception as e:
        # Если произошла ошибка, выводим полную трассировку в консоль
        traceback.print_exc()
        
        # Возвращаем шаблон с пустым списком книг и сообщением об ошибке
        return templates.TemplateResponse(
            "books.html", 
            {
                "request": request, 
                "books": [], 
                "user": None,
                "search_query": q or '',
                "current_filter": filter or 'all',
                "error": f"Ошибка загрузки книг: {str(e)}"
            }
        )

# ============ МАРШРУТЫ ДОБАВЛЕНИЯ НОВОЙ КНИГИ ============

# GET запрос для отображения формы добавления книги
@app.get("/add-book", response_class=HTMLResponse)
async def add_book_form(request: Request, db: Session = Depends(get_db)):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    
    # Если пользователь не авторизован
    if not user:
        # Редирект на страницу входа
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Если пользователь не администратор
    if not user.is_admin:
        # Редирект в каталог книг
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Отображаем форму добавления книги
    return templates.TemplateResponse("add_book.html", {"request": request, "user": user})

# POST запрос для обработки формы добавления книги
@app.post("/add-book")
async def add_book(
    request: Request,
    title: str = Form(...),                # Название книги (обязательное)
    author: str = Form(...),               # Автор (обязательное)
    genre: Optional[str] = Form(None),     # Жанр (необязательное)
    year: Optional[int] = Form(None),      # Год издания (необязательное)
    description: Optional[str] = Form(None), # Описание (необязательное)
    notes: Optional[str] = Form(None),     # Заметки (необязательное)
    content: Optional[str] = Form(None),   # Содержание (необязательное)
    image: Optional[UploadFile] = File(None), # Изображение (необязательное)
    db: Session = Depends(get_db)
):
    # Получаем ID пользователя из cookie
    user_id = request.cookies.get("user_id")
    user = None
    if user_id:
        # Ищем пользователя по ID
        user = db.query(models.User).filter(models.User.id == int(user_id)).first()
    
    # Если пользователь не найден
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Если пользователь не администратор
    if not user.is_admin:
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Преобразуем год в целое число, если он указан и является числом
    year_int = None
    if year and str(year).isdigit():
        year_int = int(year)
    
    # Создаем объект книги
    book = models.Book(
        title=title,                # Название
        author=author,              # Автор
        genre=genre,                # Жанр
        year=year_int,              # Год (может быть None)
        description=description,    # Описание
        notes=notes,                # Заметки
        content=content,            # Содержание
        added_by=user.id,           # Кто добавил (ID пользователя)
        date_added=date.today()     # Сегодняшняя дата
    )
    
    # Добавляем книгу в сессию БД
    db.add(book)
    # Сохраняем изменения, чтобы получить ID книги
    db.commit()
    # Обновляем объект книги из БД (получаем сгенерированный ID)
    db.refresh(book)
    
    # Если загружено изображение
    if image and image.filename:
        try:
            # Сохраняем изображение на диск
            filename = save_upload_file_simple(image, book.id)
            if filename:
                # Обновляем имя файла изображения в объекте книги
                book.image_filename = filename
                # Сохраняем изменения в БД
                db.commit()
                # Выводим сообщение об успешном сохранении
                print(f"✅ Изображение сохранено: {filename}")
        except Exception as e:
            # В случае ошибки выводим сообщение
            print(f"❌ Ошибка сохранения изображения: {e}")
    
    # Выводим сообщение об успешном добавлении книги
    print(f"✅ Книга '{title}' добавлена с ID: {book.id}")
    # Редирект в каталог книг
    return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)

# ============ МАРШРУТ ДЕТАЛЬНОЙ СТРАНИЦЫ КНИГИ ============

@app.get("/book/{book_id}", response_class=HTMLResponse)
async def book_detail(
    request: Request,
    book_id: int,  # Параметр пути (извлекается из URL)
    db: Session = Depends(get_db)
):
    try:
        # Получаем текущего пользователя
        user = get_current_user(request, db)
        # Ищем книгу по ID
        book = db.query(models.Book).filter(models.Book.id == book_id).first()
        
        # Если книга не найдена
        if not book:
            # Редирект в каталог книг
            return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
        
        # Получаем все комментарии к этой книге
        comments = db.query(models.Comment).filter(models.Comment.book_id == book_id).all()
        # Получаем URL изображения книги
        image_url = get_book_image_url(book)
        
        # Ищем запись UserBook для текущего пользователя и этой книги
        user_book = None
        if user:
            user_book = db.query(models.UserBook).filter(
                models.UserBook.book_id == book_id,
                models.UserBook.user_id == user.id
            ).first()
        
        # Создаем список комментариев с информацией о пользователях
        comments_with_users = []
        for comment in comments:
            # Для каждого комментария находим пользователя, который его оставил
            comment_user = db.query(models.User).filter(models.User.id == comment.user_id).first()
            # Добавляем в список словарь с комментарием и пользователем
            comments_with_users.append({
                'comment': comment,
                'user': comment_user
            })
        
        # Форматируем дату добавления книги
        date_added_str = "Не указана"
        if book.date_added:
            try:
                # Преобразуем дату в строку в формате ДД.ММ.ГГГГ
                date_added_str = book.date_added.strftime('%d.%m.%Y')
            except:
                # Если ошибка форматирования, оставляем "Не указана"
                pass
        
        # Возвращаем детальную страницу книги
        return templates.TemplateResponse(
            "book_detail.html",
            {
                "request": request,          # Объект запроса
                "book": book,                # Объект книги
                "comments": comments_with_users, # Комментарии с пользователями
                "user": user,                # Текущий пользователь
                "image_url": image_url,      # URL изображения
                "user_book": user_book,      # Статус книги для пользователя
                "date_added_str": date_added_str, # Отформатированная дата
                "models": models             # Модуль models для шаблона
            }
        )
        
    except Exception as e:
        # В случае ошибки выводим информацию в консоль
        print(f"❌ ERROR in /book/{book_id}: {str(e)}")
        traceback.print_exc()
        
        # Возвращаем простую HTML страницу с ошибкой
        return HTMLResponse(f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Ошибка</title>
            <style>
                body {{ font-family: Arial, sans-serif; padding: 20px; text-align: center; }}
                .error {{ color: #c62828; margin: 50px auto; max-width: 600px; }}
                .btn {{ display: inline-block; margin-top: 20px; padding: 10px 20px; background: #3498db; color: white; text-decoration: none; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="error">
                <h1>⚠️ Ошибка загрузки страницы</h1>
                <p>При загрузке страницы книги произошла ошибка.</p>
                <p><strong>Сообщение:</strong> {str(e)[:200]}</p>
                <a href="/books" class="btn">← Вернуться к каталогу</a>
            </div>
        </body>
        </html>
        """)

# ============ МАРШРУТ ОБНОВЛЕНИЯ СТАТУСА КНИГИ ============

@app.post("/book/{book_id}/update-status")
async def update_book_status(
    request: Request,
    book_id: int,
    read_status: str = Form(...),          # Новый статус чтения
    user_rating: Optional[int] = Form(None), # Оценка пользователя
    user_notes: Optional[str] = Form(None),  # Заметки пользователя
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Если пользователь не авторизован
    if not user:
        # Редирект на страницу входа с параметром next для возврата
        return RedirectResponse(url=f"/login?next=/book/{book_id}", status_code=status.HTTP_303_SEE_OTHER)
    
    # Ищем книгу по ID
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    # Если книга не найдена
    if not book:
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Ищем существующую запись UserBook для этого пользователя и книги
    user_book = db.query(models.UserBook).filter(
        models.UserBook.book_id == book_id,
        models.UserBook.user_id == user.id
    ).first()
    
    # Получаем текущую дату
    today_date = date.today()
    
    # Если запись UserBook уже существует
    if user_book:
        # Обновляем статус чтения
        setattr(user_book, 'read_status', read_status)
        
        # Обработка оценки пользователя
        if user_rating is not None:
            try:
                # Пытаемся преобразовать в целое число
                setattr(user_book, 'user_rating', int(user_rating))
            except (ValueError, TypeError):
                # Если не удается, устанавливаем 0
                setattr(user_book, 'user_rating', 0)
        
        # Обработка заметок пользователя
        if user_notes is not None:
            setattr(user_book, 'user_notes', user_notes)
        
        # Обновляем даты в зависимости от статуса
        if read_status == "reading":
            # Если начал читать и дата начала не установлена
            if getattr(user_book, 'date_started', None) is None:
                setattr(user_book, 'date_started', today_date)
        
        elif read_status == "read":
            # Если прочитал и дата окончания не установлена
            if getattr(user_book, 'date_finished', None) is None:
                setattr(user_book, 'date_finished', today_date)
            # Если дата начала не установлена
            if getattr(user_book, 'date_started', None) is None:
                setattr(user_book, 'date_started', today_date)
    else:
        # Создаем новую запись UserBook
        
        # Преобразуем рейтинг
        rating_value = 0
        if user_rating is not None:
            try:
                rating_value = int(user_rating)
            except (ValueError, TypeError):
                rating_value = 0
        
        # Определяем даты в зависимости от статуса
        date_started_val = today_date if read_status in ["reading", "read"] else None
        date_finished_val = today_date if read_status == "read" else None
        
        # Создаем словарь параметров для объекта UserBook
        user_book_params = {
            'user_id': user.id,          # ID пользователя
            'book_id': book_id,          # ID книги
            'read_status': read_status,  # Статус чтения
            'user_rating': rating_value, # Оценка
            'date_started': date_started_val,   # Дата начала
            'date_finished': date_finished_val  # Дата окончания
        }
        
        # Добавляем опциональные поля
        if user_notes is not None:
            user_book_params['user_notes'] = user_notes
        
        # Создаем объект UserBook
        user_book = models.UserBook(**user_book_params)
        # Добавляем в сессию
        db.add(user_book)
    
    try:
        # Сохраняем изменения в БД
        db.commit()
        # Выводим сообщение об успешном обновлении
        print(f"✅ Статус книги '{book.title}' обновлен: {read_status}")
    except Exception as e:
        # В случае ошибки откатываем изменения
        db.rollback()
        # Выводим сообщение об ошибке
        print(f"❌ Ошибка сохранения в БД: {e}")
        # Редирект с сообщением об ошибке
        return RedirectResponse(
            url=f"/book/{book_id}?error=Ошибка сохранения", 
            status_code=status.HTTP_303_SEE_OTHER
        )
    
    # Редирект обратно на страницу книги
    return RedirectResponse(url=f"/book/{book_id}", status_code=status.HTTP_303_SEE_OTHER)

# ============ МАРШРУТ ДОБАВЛЕНИЯ КОММЕНТАРИЯ ============

@app.post("/book/{book_id}/add-comment")
async def add_comment(
    request: Request,
    book_id: int,
    text: str = Form(...),                # Текст комментария
    rating: Optional[int] = Form(0),      # Оценка (по умолчанию 0)
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Если пользователь не авторизован
    if not user:
        return RedirectResponse(url=f"/login?next=/book/{book_id}", status_code=status.HTTP_303_SEE_OTHER)
    
    # Создаем объект комментария
    comment = models.Comment(
        book_id=book_id,     # ID книги
        user_id=user.id,     # ID пользователя
        text=text,           # Текст комментария
        rating=rating or 0   # Оценка (или 0 если None)
    )
    
    # Добавляем комментарий в сессию
    db.add(comment)
    # Сохраняем изменения
    db.commit()
    
    # Редирект обратно на страницу книги
    return RedirectResponse(url=f"/book/{book_id}", status_code=status.HTTP_303_SEE_OTHER)

# ============ МАРШРУТЫ РЕДАКТИРОВАНИЯ КНИГИ ============

# GET запрос для отображения формы редактирования
@app.get("/book/{book_id}/edit", response_class=HTMLResponse)
async def edit_book_form(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Проверяем, что пользователь авторизован и является администратором
    if not user or not user.is_admin:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Ищем книгу по ID
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    # Если книга не найдена
    if not book:
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Отображаем форму редактирования
    return templates.TemplateResponse(
        "edit_book.html",
        {
            "request": request,
            "book": book,
            "user": user
        }
    )

# POST запрос для обработки формы редактирования
@app.post("/book/{book_id}/edit")
async def edit_book(
    request: Request,
    book_id: int,
    title: str = Form(...),
    author: str = Form(...),
    genre: Optional[str] = Form(None),
    year: Optional[int] = Form(None),
    description: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    content: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Проверяем права администратора
    if not user or not user.is_admin:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Ищем книгу по ID
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    # Если книга не найдена
    if not book:
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Обновляем основные поля книги
    book.title = title
    book.author = author
    
    # Обновляем опциональные поля, если они переданы
    if genre is not None:
        book.genre = genre
    
    # Обработка года издания
    if year is not None:
        try:
            # Пытаемся преобразовать в целое число
            book.year = int(year) if str(year).isdigit() else None
        except:
            # В случае ошибки устанавливаем None
            book.year = None
    
    if description is not None:
        book.description = description
    
    if notes is not None:
        book.notes = notes
    
    if content is not None:
        book.content = content
    
    # Обработка нового изображения
    if image and image.filename:
        try:
            # Сохраняем новое изображение
            filename = save_upload_file_simple(image, book.id)
            if filename:
                # Удаляем старое изображение с диска
                if book.image_filename:
                    try:
                        # Полный путь к старому изображению в статике
                        old_static_path = STATIC_IMG_DIR / book.image_filename
                        # Если файл существует, удаляем его
                        if old_static_path.exists():
                            old_static_path.unlink()
                        
                        # Полный путь к старому изображению в папке загрузок
                        old_upload_path = UPLOAD_DIR / book.image_filename
                        # Если файл существует, удаляем его
                        if old_upload_path.exists():
                            old_upload_path.unlink()
                    except Exception as e:
                        # Выводим предупреждение, если не удалось удалить старое изображение
                        print(f"⚠️ Ошибка удаления старого изображения: {e}")
                
                # Обновляем имя файла в объекте книги
                book.image_filename = filename
                # Выводим сообщение об успешном обновлении
                print(f"✅ Новое изображение сохранено: {filename}")
        except Exception as e:
            # Выводим сообщение об ошибке обновления изображения
            print(f"❌ Ошибка при обновлении изображения: {e}")
    
    # Сохраняем изменения в БД
    db.commit()
    # Выводим сообщение об успешном обновлении
    print(f"✅ Книга '{title}' обновлена")
    
    # Редирект на страницу книги
    return RedirectResponse(url=f"/book/{book_id}", status_code=status.HTTP_303_SEE_OTHER)

# ============ МАРШРУТ УДАЛЕНИЯ КНИГИ ============

@app.get("/book/{book_id}/delete")
async def delete_book(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Проверяем, что пользователь авторизован и является администратором
    if user and user.is_admin:
        # Ищем книгу по ID
        book = db.query(models.Book).filter(models.Book.id == book_id).first()
        # Если книга найдена
        if book:
            # Удаляем связанные записи из таблицы user_books
            db.query(models.UserBook).filter(models.UserBook.book_id == book_id).delete()
            # Удаляем связанные комментарии
            db.query(models.Comment).filter(models.Comment.book_id == book_id).delete()
            
            # Удаляем изображение книги с диска
            if book.image_filename:
                try:
                    # Удаляем из статической папки
                    static_path = STATIC_IMG_DIR / book.image_filename
                    if static_path.exists():
                        static_path.unlink()
                        print(f"✅ Изображение удалено из static: {book.image_filename}")
                    
                    # Удаляем из папки загрузок
                    upload_path = UPLOAD_DIR / book.image_filename
                    if upload_path.exists():
                        upload_path.unlink()
                        print(f"✅ Изображение удалено из uploads: {book.image_filename}")
                except Exception as e:
                    # Выводим предупреждение об ошибке удаления изображения
                    print(f"⚠️ Ошибка удаления изображения: {e}")
            
            # Удаляем саму книгу
            db.delete(book)
            # Сохраняем изменения
            db.commit()
            # Выводим сообщение об успешном удалении
            print(f"✅ Книга '{book.title}' удалена")
    
    # Редирект в каталог книг
    return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)

# ============ МАРШРУТ ПРОВЕРКИ АДМИНИСТРАТОРА ============

@app.get("/check-admin")
async def check_admin(db: Session = Depends(get_db)):
    # Ищем администратора в базе данных
    admin = db.query(models.User).filter(
        models.User.email == "admin@library.com",  # По email
        models.User.is_admin == True               # И флаг is_admin = True
    ).first()
    
    # Если администратор найден
    if admin:
        return {
            "status": "exists",                    # Статус
            "message": "Администратор уже существует",  # Сообщение
            "email": admin.email,                  # Email администратора
            "username": admin.username,            # Имя администратора
        }
    else:
        # Если администратор не найден
        return {
            "status": "not_found",                 # Статус
            "message": "Администратор не найден"   # Сообщение
        }

# ============ МАРШРУТ ИНИЦИАЛИЗАЦИИ БАЗЫ ДАННЫХ ============

@app.get("/init-db")
async def init_db(db: Session = Depends(get_db)):
    # Считаем количество книг в базе данных
    books_count = db.query(models.Book).count()
    
    # Если книг нет
    if books_count == 0:
        # Создаем тестовую книгу
        test_book = models.Book(
            title="Мастер и Маргарита",       # Название
            author="Михаил Булгаков",        # Автор
            genre="Роман",                   # Жанр
            year=1967,                       # Год
            description="Один из величайших романов XX века", # Описание
            notes="Классика русской литературы",  # Заметки
            added_by=1,                      # Кто добавил (ID пользователя)
            date_added=date.today()          # Дата добавления
        )
        # Добавляем книгу в сессию
        db.add(test_book)
        # Сохраняем изменения
        db.commit()
        # Возвращаем информацию о созданной книге
        return {
            "message": "База данных инициализирована",  # Сообщение
            "book_added": True,                         # Флаг добавления
            "book_title": "Мастер и Маргарита"          # Название книги
        }
    
    # Если книги уже есть
    return {"message": f"В базе уже есть {books_count} книг"}

# ============ МАРШРУТ ОТЛАДКИ СЕССИИ ============

@app.get("/debug-session")
async def debug_session(request: Request, db: Session = Depends(get_db)):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    
    # Если пользователь авторизован
    if user:
        # Получаем все записи UserBook для этого пользователя
        user_books = db.query(models.UserBook).filter(
            models.UserBook.user_id == user.id
        ).all()
        
        # Создаем список с информацией о книгах пользователя
        books_info = []
        for user_book in user_books:
            # Для каждой записи UserBook находим соответствующую книгу
            book = db.query(models.Book).filter(models.Book.id == user_book.book_id).first()
            if book:
                # Добавляем информацию в список
                books_info.append({
                    "book_id": book.id,                   # ID книги
                    "title": book.title,                  # Название
                    "status": user_book.read_status,      # Статус чтения
                    "user_rating": user_book.user_rating, # Оценка
                    "date_started": user_book.date_started, # Дата начала
                    "date_finished": user_book.date_finished # Дата окончания
                })
        
        # Возвращаем информацию о пользователе и его книгах
        return {
            "user": {
                "id": user.id,             # ID пользователя
                "username": user.username, # Имя пользователя
                "email": user.email,       # Email
                "is_admin": user.is_admin  # Администратор?
            },
            "user_books": books_info,      # Список книг пользователя
            "total_books": len(books_info) # Количество книг
        }
    
    # Если пользователь не авторизован
    return {"message": "Пользователь не авторизован"}

# ============ МАРШРУТ ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ============

@app.get("/profile")
async def user_profile(request: Request, db: Session = Depends(get_db)):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    
    # Если пользователь не авторизован
    if not user:
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    
    # Получаем все записи UserBook для этого пользователя
    user_books = db.query(models.UserBook).filter(
        models.UserBook.user_id == user.id
    ).all()
    
    # Подсчитываем статистику
    stats = {
        "total": len(user_books),  # Всего книг
        "read": len([ub for ub in user_books if ub.read_status == "read"]),  # Прочитано
        "reading": len([ub for ub in user_books if ub.read_status == "reading"]),  # Читаю сейчас
        "plan_to_read": len([ub for ub in user_books if ub.read_status == "plan_to_read"])  # Планирую
    }
    
    # Создаем список книг с детальной информацией
    user_books_with_details = []
    for user_book in user_books:
        # Находим книгу по ID
        book = db.query(models.Book).filter(models.Book.id == user_book.book_id).first()
        if book:
            # Добавляем информацию о книге и статусе
            user_books_with_details.append({
                "book": book,                    # Объект книги
                "read_status": user_book.read_status,  # Статус чтения
                "user_rating": user_book.user_rating,  # Оценка
                "user_notes": user_book.user_notes,    # Заметки
                "date_started": user_book.date_started,   # Дата начала
                "date_finished": user_book.date_finished  # Дата окончания
            })
    
    # Отображаем страницу профиля
    return templates.TemplateResponse(
        "profile.html",
        {
            "request": request,              # Объект запроса
            "user": user,                    # Текущий пользователь
            "stats": stats,                  # Статистика
            "user_books": user_books_with_details  # Книги пользователя
        }
    )

# ============ МАРШРУТ ОЧИСТКИ ИЗОБРАЖЕНИЙ ============

@app.get("/cleanup-images")
async def cleanup_images(db: Session = Depends(get_db)):
    """Удаляет изображения, которые не привязаны к книгам"""
    try:
        # Создаем множество для хранения всех изображений в папке
        all_images = set()
        
        # Для каждого поддерживаемого расширения
        for ext in ['jpg', 'jpeg', 'png', 'gif']:
            # Ищем файлы с этим расширением в нижнем регистре
            all_images.update(STATIC_IMG_DIR.glob(f'*.{ext}'))
            # Ищем файлы с этим расширением в верхнем регистре
            all_images.update(STATIC_IMG_DIR.glob(f'*.{ext.upper()}'))
        
        # Получаем все книги из базы данных
        books = db.query(models.Book).all()
        # Создаем множество для хранения имен используемых изображений
        used_images = set()
        for book in books:
            if book.image_filename:
                # Добавляем имя файла в множество используемых
                used_images.add(book.image_filename)
        
        # Создаем список для хранения имен удаленных изображений
        unused_images = []
        # Проходим по всем найденным изображениям
        for image_path in all_images:
            # Если имя файла не в множестве используемых
            if image_path.name not in used_images:
                try:
                    # Удаляем файл из статической папки
                    image_path.unlink()
                    # Формируем путь к файлу в папке загрузок
                    upload_path = UPLOAD_DIR / image_path.name
                    # Если файл существует в папке загрузок, удаляем его
                    if upload_path.exists():
                        upload_path.unlink()
                    
                    # Добавляем имя файла в список удаленных
                    unused_images.append(image_path.name)
                except Exception as e:
                    # Выводим ошибку удаления файла
                    print(f"Ошибка удаления {image_path.name}: {e}")
        
        # Возвращаем результат очистки
        return {
            "message": "Очистка завершена",          # Сообщение
            "unused_images_deleted": len(unused_images),  # Количество удаленных
            "unused_images": unused_images[:10]      # Первые 10 удаленных файлов
        }
    
    except Exception as e:
        # В случае ошибки возвращаем информацию об ошибке
        return {
            "message": "Ошибка при очистке",
            "error": str(e)
        }

# ============ МАРШРУТ ПРИНУДИТЕЛЬНОГО СОЗДАНИЯ АДМИНИСТРАТОРА ============

@app.get("/force-create-admin")
async def force_create_admin(db: Session = Depends(get_db)):
    """Принудительно создает администратора"""
    try:
        admin_email = "admin@library.com"
        
        # Проверяем, существует ли уже админ
        existing_admin = db.query(models.User).filter(
            models.User.email == admin_email
        ).first()
        
        # Если администратор уже существует
        if existing_admin:
            return {
                "status": "already_exists",    # Статус
                "message": "Администратор уже существует",  # Сообщение
                "email": existing_admin.email, # Email
                "username": existing_admin.username  # Имя
            }
        
        # Создаем нового администратора
        admin = models.User(
            email=admin_email,          # Email
            username="Администратор",   # Имя
            password="admin123",        # Пароль (следует изменить!)
            is_admin=True,              # Флаг администратора
            is_active=True              # Активен
        )
        
        # Добавляем в сессию
        db.add(admin)
        # Сохраняем изменения
        db.commit()
        
        # Возвращаем информацию о созданном администраторе
        return {
            "status": "created",        # Статус
            "message": "Администратор создан",  # Сообщение
            "email": admin_email,       # Email
            "password": "admin123"      # Пароль
        }
        
    except Exception as e:
        # В случае ошибки возвращаем информацию об ошибке
        return {
            "status": "error",          # Статус
            "message": f"Ошибка: {str(e)}"  # Сообщение с ошибкой
        }

# ============ ТЕСТОВЫЙ МАРШРУТ ДЛЯ USERBOOK ============

@app.get("/test-userbook")
async def test_userbook(db: Session = Depends(get_db)):
    """Тестирование функциональности UserBook"""
    # Ищем тестового пользователя
    test_user = db.query(models.User).filter(
        models.User.email == "test@test.com"
    ).first()
    
    # Если тестового пользователя нет, создаем его
    if not test_user:
        test_user = models.User(
            email="test@test.com",              # Email
            username="Тестовый пользователь",   # Имя
            password="test123",                 # Пароль
            is_admin=False,                     # Не администратор
            is_active=True                      # Активен
        )
        db.add(test_user)
        db.commit()
        db.refresh(test_user)  # Обновляем объект из БД
    
    # Получаем первую книгу из базы данных
    book = db.query(models.Book).first()
    
    # Если книг нет, создаем тестовую книгу
    if not book:
        book = models.Book(
            title="Тестовая книга",     # Название
            author="Тестовый автор",    # Автор
            genre="Тест",               # Жанр
            year=2023,                  # Год
            description="Тестовое описание",  # Описание
            added_by=test_user.id,      # Кто добавил
            date_added=date.today()     # Дата добавления
        )
        db.add(book)
        db.commit()
        db.refresh(book)  # Обновляем объект из БД
    
    # Создаем запись UserBook
    user_book = models.UserBook(
        user_id=test_user.id,           # ID пользователя
        book_id=book.id,                # ID книги
        read_status="reading",          # Статус "читаю"
        user_rating=4,                  # Оценка 4
        user_notes="Тестовая заметка",  # Заметка
        date_started=date.today()       # Дата начала чтения
    )
    
    # Добавляем в сессию
    db.add(user_book)
    # Сохраняем изменения
    db.commit()
    
    # Возвращаем информацию о созданной записи
    return {
        "message": "Тестовая запись UserBook создана",  # Сообщение
        "user_id": test_user.id,       # ID пользователя
        "book_id": book.id,            # ID книги
        "book_title": book.title,      # Название книги
        "status": "reading",           # Статус
        "rating": 4                    # Оценка
    }

# ============ МАРШРУТ ЧТЕНИЯ КНИГИ ============

@app.get("/book/{book_id}/read", response_class=HTMLResponse)
async def read_book(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    # Получаем текущего пользователя
    user = get_current_user(request, db)
    # Ищем книгу по ID
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    # Если книга не найдена
    if not book:
        return RedirectResponse(url="/books", status_code=status.HTTP_303_SEE_OTHER)
    
    # Ищем запись UserBook для этого пользователя и книги
    user_book = None
    if user:
        user_book = db.query(models.UserBook).filter(
            models.UserBook.book_id == book_id,
            models.UserBook.user_id == user.id
        ).first()
    
    # Отображаем страницу чтения книги
    return templates.TemplateResponse(
        "read_book.html",
        {
            "request": request,      # Объект запроса
            "book": book,            # Объект книги
            "user": user,            # Текущий пользователь
            "user_book": user_book   # Статус книги для пользователя
        }
    )

# ============ ПРОСТОЙ ТЕСТОВЫЙ МАРШРУТ ============

@app.get("/test")
async def test_route():
    # Простой маршрут для проверки работы сервера
    return {"message": "Сервер работает!", "status": "ok"}

# ============ МАРШРУТ ПРОВЕРКИ ПОДКЛЮЧЕНИЯ К БД ============

@app.get("/test-db")
async def test_db_connection(db: Session = Depends(get_db)):
    try:
        # Считаем количество книг в базе данных
        book_count = db.query(models.Book).count()
        # Считаем количество пользователей в базе данных
        user_count = db.query(models.User).count()
        
        # Возвращаем информацию о подключении
        return {
            "status": "success",                         # Статус
            "books_count": book_count,                   # Количество книг
            "users_count": user_count,                   # Количество пользователей
            "message": "Подключение к базе данных работает"  # Сообщение
        }
    except Exception as e:
        # В случае ошибки возвращаем информацию об ошибке
        return {
            "status": "error",                           # Статус
            "message": f"Ошибка подключения к БД: {str(e)}"  # Сообщение с ошибкой
        }

# ============ МАРШРУТ СОЗДАНИЯ ТЕСТОВОЙ КНИГИ ============

@app.get("/create-test-book")
async def create_test_book(db: Session = Depends(get_db)):
    """Создает тестовую книгу для проверки"""
    try:
        # Проверяем, есть ли уже тестовая книга с таким названием
        existing_book = db.query(models.Book).filter(
            models.Book.title == "Новогодняя сказка"
        ).first()
        
        # Если тестовая книга уже существует
        if existing_book:
            return {
                "message": "Тестовая книга уже существует",  # Сообщение
                "book_id": existing_book.id,            # ID существующей книги
                "title": existing_book.title            # Название
            }
        
        # Создаем тестовую книгу
        test_book = models.Book(
            title="Новогодняя сказка",                 # Название
            author="Дедушка Мороз",                    # Автор
            genre="Сказка",                            # Жанр
            year=2023,                                 # Год
            description="Волшебная новогодняя история о приключениях в зимнем лесу",  # Описание
            notes="Идеальная книга для чтения в праздники",  # Заметки
            content="""<h1>Глава 1: Начало приключений</h1>
<p>В канун Нового года в далеком зимнем лесу происходили чудеса...</p>
<p>Снег тихо падал на землю, покрывая все вокруг белым пушистым одеялом...</p>""",  # Содержание
            added_by=1,                                # Кто добавил (ID пользователя)
            date_added=date.today()                    # Дата добавления
        )
        
        # Добавляем книгу в сессию
        db.add(test_book)
        # Сохраняем изменения
        db.commit()
        # Обновляем объект из БД (получаем сгенерированный ID)
        db.refresh(test_book)
        
        # Возвращаем информацию о созданной книге
        return {
            "message": "Тестовая книга создана",       # Сообщение
            "book_id": test_book.id,                   # ID книги
            "title": test_book.title,                  # Название
            "author": test_book.author                 # Автор
        }
        
    except Exception as e:
        # В случае ошибки возвращаем информацию об ошибке
        return {
            "message": f"Ошибка создания тестовой книги: {str(e)}",  # Сообщение
            "error": str(e)                               # Текст ошибки
        }

# ============ ПРОСТОЙ ТЕСТОВЫЙ МАРШРУТ ДЛЯ КНИГИ ============

@app.get("/book-test/{book_id}", response_class=HTMLResponse)
async def book_test(
    request: Request,
    book_id: int,
    db: Session = Depends(get_db)
):
    """Простой тестовый маршрут для книги"""
    # Ищем книгу по ID
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    
    # Если книга не найдена
    if not book:
        return HTMLResponse(f"<h1>Книга с ID {book_id} не найдена</h1>")
    
    # Возвращаем простую HTML страницу с информацией о книге
    return HTMLResponse(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Тест книги</title>
        <style>
            body {{ font-family: Arial, sans-serif; padding: 20px; }}
            .book {{ border: 1px solid #ddd; padding: 20px; border-radius: 10px; max-width: 600px; margin: 0 auto; }}
            h1 {{ color: #333; }}
            p {{ color: #666; line-height: 1.6; }}
        </style>
    </head>
    <body>
        <div class="book">
            <h1>{book.title}</h1>
            <p><strong>Автор:</strong> {book.author}</p>
            <p><strong>Жанр:</strong> {book.genre or 'Не указан'}</p>
            <p><strong>Год:</strong> {book.year or 'Не указан'}</p>
            <p><strong>Описание:</strong> {book.description or 'Нет описания'}</p>
            <p><strong>Добавлена:</strong> {book.date_added}</p>
            <hr>
            <p><a href="/books">← Вернуться к каталогу</a></p>
        </div>
    </body>
    </html>
    """)

# ============ УПРОЩЕННАЯ ВЕРСИЯ КАТАЛОГА ДЛЯ ОТЛАДКИ ============

@app.get("/books-test", response_class=HTMLResponse)
async def books_test(
    request: Request, 
    db: Session = Depends(get_db),
    q: Optional[str] = None  # Параметр поиска
):
    """Упрощенная версия каталога для отладки"""
    try:
        # Получаем текущего пользователя
        user = get_current_user(request, db)
        
        # Начинаем строить запрос к таблице книг
        books_query = db.query(models.Book)
        
        # Если есть поисковый запрос
        if q:
            # Фильтруем книги по названию или автору
            books_query = books_query.filter(
                or_(
                    models.Book.title.ilike(f"%{q}%"),
                    models.Book.author.ilike(f"%{q}%")
                )
            )
        
        # Выполняем запрос, сортируем по названию
        books = books_query.order_by(models.Book.title).all()
        
        # Создаем список для хранения информации о книгах
        books_list = []
        for book in books:
            # Добавляем информацию о каждой книге
            books_list.append({
                'id': book.id,                      # ID
                'title': book.title,                # Название
                'author': book.author,              # Автор
                'genre': book.genre,                # Жанр
                'year': book.year,                  # Год
                'description': book.description,    # Описание
                'user_status': None,                # Статус (в упрощенной версии всегда None)
                'image_url': get_book_image_url(book),  # URL изображения
            })
        
        # Отображаем упрощенный шаблон
        return templates.TemplateResponse(
            "books_test.html", 
            {
                "request": request,       # Объект запроса
                "books": books_list,      # Список книг
                "user": user,             # Текущий пользователь
                "search_query": q or ''   # Поисковый запрос
            }
        )
    except Exception as e:
        # В случае ошибки отображаем шаблон с пустым списком
        return templates.TemplateResponse(
            "books_test.html", 
            {
                "request": request, 
                "books": [], 
                "user": None,
                "search_query": q or '',
                "error": str(e)  # Текст ошибки
            }
        )

# ============ МАРШРУТ ОТЛАДКИ КНИГИ ============

@app.get("/debug-book/{book_id}")
async def debug_book(book_id: int, db: Session = Depends(get_db)):
    try:
        # Ищем книгу по ID
        book = db.query(models.Book).filter(models.Book.id == book_id).first()
        
        # Если книга не найдена
        if not book:
            return {"error": "Book not found"}  # Сообщение об ошибке
        
        # Возвращаем информацию о книге
        return {
            "id": book.id,                    # ID книги
            "title": book.title,              # Название
            "author": book.author,            # Автор
            "date_added": str(book.date_added),  # Дата добавления (как строка)
            "has_date_added": bool(book.date_added)  # Есть ли дата добавления
        }
        
    except Exception as e:
        # В случае ошибки возвращаем информацию об ошибке
        return {"error": str(e), "traceback": traceback.format_exc()}

# ============ ТОЧКА ВХОДА ПРИ ЗАПУСКЕ СКРИПТА ============

if __name__ == "__main__":
    # Импортируем uvicorn для запуска сервера
    import uvicorn
    # Запускаем сервер Uvicorn
    # app - экземпляр FastAPI приложения
    # host="0.0.0.0" - слушать на всех сетевых интерфейсах
    # port=8000 - порт по умолчанию для FastAPI
    uvicorn.run(app, host="0.0.0.0", port=8000)