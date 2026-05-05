import uuid
import os
from datetime import datetime, timedelta
from bot.database.create import *


async def create_link(expires_at: str = None, points: int = 1):
    """
    Создаёт запись о QR-коде в таблице qrcodes.
    Возвращает кортеж (uuid, deep_link).
    """
    bot_username = os.getenv("BOT_USERNAME")
    if not bot_username:
        raise ValueError("Переменная окружения BOT_USERNAME не установлена")

    new_uuid = uuid.uuid4()
    deep_link = f"https://t.me/{bot_username}?start=qr_{new_uuid}"

    query = """
        INSERT INTO qrcodes (id, expires_at, point, link)
        VALUES (?, ?, ?, ?)
    """

    async with connect(DB_PATH) as conn:
        await conn.execute(query, (str(new_uuid), expires_at, points, deep_link))
        await conn.commit()

    return new_uuid, deep_link




