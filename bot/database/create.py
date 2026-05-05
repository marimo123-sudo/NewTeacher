from aiosqlite import connect, Row

DB_PATH = "database.db"

admins = [1498209392]


async def get_db_connection():
    """Возвращает открытое соединение с БД (не забыть закрыть!)."""
    conn = await connect(DB_PATH)
    return conn

async def create_tables():
    """Создаёт все необходимые таблицы, если их нет."""
    conn = await get_db_connection()
    try:
        # Включаем поддержку внешних ключей (опционально)
        await conn.execute("PRAGMA foreign_keys = ON")
        
        # Таблица users
        await conn.execute(
        """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                tg_id INTEGER UNIQUE,
                name TEXT,
                username TEXT,
                is_male INTEGER,
                course INTEGER DEFAULT 1,
                points INTEGER DEFAULT 0,
                group_id INTEGER DEFAULT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица groups

        await conn.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY,
                name TEXT,
                description TEXT
            )
        """)

        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    description TEXT,
                    location TEXT DEFAULT '',
                    image_id INTEGER DEFAULT 0
                )
            """
        )
        
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS groups_events (
                id INTEGER PRIMARY KEY,
                group_id INTEGER,
                event_id INTEGER
                )
            """
        )

        # Таблица admins
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY,
                tg_id INTEGER UNIQUE,
                FOREIGN KEY (tg_id) REFERENCES users(tg_id) ON DELETE CASCADE
            )
        """)


        # Таблица qrcodes
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS qrcodes (
                id TEXT,
                expires_at TIMESTAMP,    
                point INTEGER DEFAULT 1,
                link TEXT
            )
        """)



        # Таблица qrmarks
        await conn.execute(
            """
            CREATE TABLE IF NOT EXISTS qr_marks (
                tg_id INTEGER,
                qrcode_id TIMESTAMP NOT NULL,               
                points_reward INTEGER DEFAULT 1,
                marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Добавление администраторов
        for tg_id_str in admins:
            tg_id = int(tg_id_str)
            # Сначала добавляем пользователя (если отсутствует)
            await conn.execute(f"""
                INSERT OR IGNORE INTO users (tg_id, name, username, course, points) 
                VALUES (?, 'Администратор{admins.index(tg_id)}', '', 1, 0)
            """, (tg_id,))
            # Теперь добавляем запись в admins
            await conn.execute("INSERT OR IGNORE INTO admins (tg_id) VALUES (?)", (tg_id,))

        await conn.commit()
    finally:
        await conn.close()