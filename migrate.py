# Добавляем текущую директорию в путь Python для импорта наших модулей
import sys
# Добавляем путь '.' (текущая директория) в sys.path
# Это позволяет Python находить наши модули при запуске скрипта
sys.path.append('.')

# Импортируем необходимые компоненты
from database import SessionLocal, engine  # Импортируем SessionLocal для сессий и engine для подключения к БД
import models                             # Импортируем модели таблиц (определения классов)
from sqlalchemy import text               # Импортируем text для выполнения сырых SQL запросов

# Выводим сообщение о начале миграции
print("🚀 Начало миграции базы данных...")
print("=" * 50)  # Разделительная линия из 50 знаков "="

# Создаем все таблицы из моделей (если их еще нет)
# Base.metadata содержит информацию о всех моделях (таблицах)
# create_all(bind=engine) создает все таблицы в указанной базе данных
# Если таблицы уже существуют, ничего не происходит
models.Base.metadata.create_all(bind=engine)

# Создаем сессию для работы с базой данных
# SessionLocal() создает новый объект сессии SQLAlchemy
db = SessionLocal()

try:
    # Проверяем существующие таблицы
    print("🔄 Проверяем существующие таблицы...")
    
    # Проверяем существование таблицы user_books
    try:
        # Выполняем SQL запрос для проверки существования таблицы user_books
        # sqlite_master - системная таблица SQLite с информацией о всех таблицах
        # WHERE type='table' AND name='user_books' ищем таблицу с именем 'user_books'
        result = db.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='user_books'")).fetchone()
        
        # Если таблица не существует
        # result будет None, если таблица не найдена
        if not result:
            print("📋 Создаем таблицу user_books...")
            # Создаем таблицу user_books с полями для связи пользователей и книг
            db.execute(text("""
                CREATE TABLE user_books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,        # Уникальный ID записи
                    user_id INTEGER,                             # ID пользователя (ссылка на таблицу users)
                    book_id INTEGER,                             # ID книги (ссылка на таблицу books)
                    read_status VARCHAR(20) DEFAULT 'plan_to_read', # Статус чтения: plan_to_read, reading, read
                    user_rating INTEGER DEFAULT 0,               # Оценка пользователя (0-5)
                    user_notes TEXT,                             # Заметки пользователя о книге
                    date_started DATE,                           # Дата начала чтения
                    date_finished DATE,                          # Дата окончания чтения
                    FOREIGN KEY (user_id) REFERENCES users (id), # Внешний ключ на таблицу users
                    FOREIGN KEY (book_id) REFERENCES books (id)  # Внешний ключ на таблицу books
                )
            """))
            print("✅ Таблица user_books создана")
        else:
            # Если таблица уже существует
            print("✅ Таблица user_books уже существует")
    except Exception as e:
        # Обрабатываем ошибку при работе с таблицей user_books
        # Выводим сообщение об ошибке, но продолжаем выполнение скрипта
        print(f"⚠️ Ошибка при работе с user_books: {e}")
    
    # Проверяем структуру таблицы books
    print("\n🔄 Проверяем структуру таблицы books...")
    
    # Получаем информацию о столбцах таблицы books
    # PRAGMA table_info(books) - SQLite команда для получения информации о столбцах таблицы
    result = db.execute(text("PRAGMA table_info(books)")).fetchall()
    # Извлекаем только имена столбцов (второй элемент в кортеже)
    # Каждый кортеж содержит: (cid, name, type, notnull, dflt_value, pk)
    columns = [col[1] for col in result]
    
    # Выводим список столбцов для отладки
    print(f"Столбцы в books: {columns}")
    
    # Ищем старые столбцы, которые нужно перенести
    # Эти столбцы могли существовать в старой версии базы данных
    old_columns = []
    if 'read_status' in columns:
        old_columns.append('read_status')  # Старый статус чтения (теперь в user_books)
    if 'rating' in columns:
        old_columns.append('rating')       # Старый рейтинг (теперь в user_books)
    
    # Если найдены старые столбцы
    if old_columns:
        print(f"⚠️ Найдены старые столбцы: {old_columns}")
        print("ℹ️ Данные из этих столбцов будут сохранены в таблице user_books")
        
        # Переносим данные из старых столбцов в новую таблицу
        try:
            # Получаем всех пользователей из базы
            users = db.execute(text("SELECT id FROM users")).fetchall()
            
            if users:
                print(f"👥 Найдено {len(users)} пользователей")
                
                # Для каждого пользователя создаем записи в user_books
                for user in users:
                    user_id = user[0]  # Получаем ID пользователя (первый элемент кортежа)
                    
                    # Если есть старый столбец read_status, получаем книги со статусами
                    if 'read_status' in columns:
                        # Находим все книги, у которых есть старые статусы или рейтинги
                        # IS NOT NULL проверяет, что поле не пустое
                        books_with_status = db.execute(text("""
                            SELECT id, read_status, rating 
                            FROM books 
                            WHERE read_status IS NOT NULL OR rating IS NOT NULL
                        """)).fetchall()
                        
                        # Для каждой книги создаем запись в user_books
                        for book in books_with_status:
                            book_id = book[0]        # ID книги (первый элемент кортежа)
                            # Если read_status не указан, используем значение по умолчанию
                            read_status = book[1] if book[1] else 'plan_to_read'  # Статус (второй элемент)
                            # Если rating не указан, используем 0
                            rating = book[2] if book[2] else 0                   # Рейтинг (третий элемент)
                            
                            # Проверяем, нет ли уже записи для этой пары пользователь-книга
                            existing = db.execute(text("""
                                SELECT 1 FROM user_books 
                                WHERE user_id = :user_id AND book_id = :book_id
                            """), {"user_id": user_id, "book_id": book_id}).fetchone()
                            
                            # Если записи нет, создаем новую
                            # :user_id, :book_id - именованные параметры для защиты от SQL-инъекций
                            if not existing:
                                db.execute(text("""
                                    INSERT INTO user_books (user_id, book_id, read_status, user_rating)
                                    VALUES (:user_id, :book_id, :read_status, :rating)
                                """), {
                                    "user_id": user_id,
                                    "book_id": book_id,
                                    "read_status": read_status,
                                    "rating": rating
                                })
                
                # Сообщаем об успешном переносе данных
                print("✅ Старые данные перенесены в user_books")
        
        except Exception as e:
            # Обрабатываем ошибку при переносе данных
            print(f"⚠️ Ошибка при переносе данных: {e}")
    
    # Сохраняем все изменения в базе данных
    # commit() применяет все изменения (создание таблиц, вставка данных)
    db.commit()
    
    # Выводим сообщение об успешном завершении миграции
    print("\n" + "=" * 50)
    print("✅ Миграция базы данных завершена успешно!")
    print("=" * 50)
    
except Exception as e:
    # Если произошла ошибка в основном блоке кода
    print(f"❌ Ошибка миграции: {e}")
    # Откатываем изменения (rollback) если произошла ошибка
    # Это предотвращает частичное обновление базы данных
    db.rollback()
    # Импортируем и используем traceback для детальной информации об ошибке
    import traceback
    traceback.print_exc()  # Выводим полную трассировку ошибки
    
finally:
    # Всегда закрываем соединение с базой данных
    # finally выполняется независимо от того, была ошибка или нет
    db.close()