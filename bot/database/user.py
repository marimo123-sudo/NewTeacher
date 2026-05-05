from aiosqlite import *
from bot.database.create import DB_PATH, get_db_connection
import logging

logger = logging.getLogger(__name__)


async def get_all_users():
    query = "SELECT * FROM users"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query) as cursor:
                users = cursor.fetchall()
                return users
    except Exception as err:
        logger.error(f"Ошибка при получении всех пользователей: {err}")
    finally:
        await conn.close()


async def is_user_in_group(user_id):
    query = "SELECT group_id FROM users WHERE id = ?"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query, (user_id,)) as cursor:
                row = await cursor.fetchone()
                return row[0] if row and row[0] is not None else False
    except Exception as err:
        logger.error(f"Ошибка при проверке участия в группе: {err}")
        return False
    finally:
        await conn.close()


async def get_user_info(id: int):
    query = "SELECT * FROM users WHERE id = ?"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row
            async with conn.execute(query, (id,)) as cursor:
                user = await cursor.fetchone()
                return dict(user) if user else None
    except Exception as err:
        logger.error(f"Не удалось получить информацию о пользователе: {err}")
    finally:
        await conn.close()


async def insert_user(tg_id: int, username: str, name: str, biography: str,  gender: int):
    query = "INSERT INTO users (tg_id, username, name, biography, is_male) VALUES (?, ?, ?, ?, ?)"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query, (tg_id, username, name, biography, gender)):
                await conn.commit()
                return 200
    except Exception as err:
        logger.error(f"Не удалось добавить пользователя: {err}")
        return 404
    finally:
        await conn.close()



async def put_user_into_a_group(user_id, group_id):
    query = "UPDATE users SET group_id = ? WHERE id = ?"
    try:
        async with connect(DB_PATH) as conn:
            await conn.execute(query, (group_id, user_id))
            await conn.commit()
            return 200
    except Exception as err:
        logger.error(f"Не удалось обновить группу пользователя: {err}")
        return 500
    finally:
        await conn.close()
    



async def give_user_point(user_id: int, points: int = 1):
    query = "UPDATE users SET points = points + ? WHERE id = ?"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query, (points, user_id)):
                await conn.commit()
                return 200
    except Exception as err:
        logger.error(f"Не удалось добавить баллов пользователю: {err}")
    finally:
        await conn.close()

async def get_user_id(tg_id: int):
    """
    Возвращает внутренний id пользователя по его Telegram ID.
    Если пользователь не найден, возвращает None.
    """
    conn = await get_db_connection()
    try:
        query = "SELECT id FROM users WHERE tg_id = ?"
        cursor = await conn.execute(query, (tg_id,))
        row = await cursor.fetchone()
        return row[0] if row else None
    finally:
        await conn.close()



async def has_user_registered(tg_id: int) -> bool:
    conn = await get_db_connection()
    try:
        query = "SELECT 1 FROM users WHERE tg_id = ?"
        cursor = await conn.execute(query, (tg_id,))
        row = await cursor.fetchone()
        return row is not None
    except Exception as err:
        print(err)
        return False
    finally:
        await conn.close()


async def get_user_points(tg_id: int) -> int:
    conn = await get_db_connection()
    try:
        query = "SELECT points FROM users WHERE tg_id = ?"
        cursor = await conn.execute(query, (tg_id,))
        row = await cursor.fetchone()
        return row[0] if row else 0
    finally:
        await conn.close()


async def get_user_events(tg_id: int):
    """
    Возвращает список событий для группы, в которой состоит пользователь.
    """
    conn = await get_db_connection()
    try:
        conn.row_factory = Row
        # 1. Получаем group_id пользователя
        query_group = "SELECT group_id FROM users WHERE tg_id = ?"
        cursor = await conn.execute(query_group, (tg_id,))
        row = await cursor.fetchone()
        if not row or row[0] is None:
            return []
        group_id = row[0]

        # 2. Получаем события этой группы
        query_events = """
            SELECT e.* FROM events e
            JOIN groups_events ge ON e.id = ge.event_id
            WHERE ge.group_id = ?
        """
        cursor = await conn.execute(query_events, (group_id,))
        events = await cursor.fetchall()
        return [dict(e) for e in events]
    finally:
        await conn.close()


async def is_user_admin(tg_id: int) -> bool:
    """
    Проверяет, является ли пользователь администратором.
    Возвращает True, если tg_id присутствует в таблице admins.
    """
    conn = await get_db_connection()
    try:
        query = "SELECT 1 FROM admins WHERE tg_id = ?"
        cursor = await conn.execute(query, (tg_id,))
        row = await cursor.fetchone()
        return row is not None
    except Exception as err:
        print(err)
        return False
    finally:
        await conn.close()


async def get_all_admins_tg_ids() -> list:
    """
    Возвращает список telegram id всех администраторов.
    """
    conn = await get_db_connection()
    try:
        query = "SELECT tg_id FROM admins"
        cursor = await conn.execute(query)
        rows = await cursor.fetchall()
        return [row[0] for row in rows]
    except Exception as err:
        print(f"Ошибка при получении списка админов: {err}")
        return []
    finally:
        await conn.close()


async def get_group_users(group_id: int):
    query = "SELECT * FROM users WHERE group_id = ?"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row
            async with conn.execute(query, (group_id,)) as cursor:
                users = await cursor.fetchall()
                return [dict(u) for u in users]
    except Exception as err:
        print("Не удалось получить пользователей группы:", err)
        return []
    finally:
        await conn.close()


async def get_list_of_groupless_people() -> list:
    query = """
        SELECT * FROM users 
        WHERE group_id IS NULL 
        AND tg_id NOT IN (SELECT tg_id FROM admins)
    """
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row
            async with conn.execute(query) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    except Exception as err:
        logger.error(f"Не удалось получить список пользователей без групп: {err}")
        return []
    finally:
        await conn.close()