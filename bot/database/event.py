from bot.database.create import *
from bot.database.group import *


async def get_all_events():
    try:
        query = "SELECT * FROM events"
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row
            async with conn.execute(query) as cursor:
                events = await cursor.fetchall()
                return events
    except Exception as err:
        print("Не удалось получить список Событий:", err)
    finally:
        await conn.close()


async def delete_event(event_id):
    """Удаляет событие и все его связи с группами."""
    try:
        async with connect(DB_PATH) as conn:
            # Сначала удаляем связи из groups_events
            await conn.execute("DELETE FROM groups_events WHERE event_id = ?", (event_id,))
            # Затем само событие
            await conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
            await conn.commit()
            return 200
    except Exception as err:
        print(f"Не удалось удалить Событие {event_id}:", err)
        return 500
    finally:
        await conn.close()


async def get_event_info(event_id):
    query = "SELECT * FROM events WHERE id = ?"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row  # enables dictionary-like access
            async with conn.execute(query, (event_id,)) as cursor:
                row = await cursor.fetchone()
                return dict(row) if row else None
    except Exception as err:
        print("Не удалось получить информацию о Событии:", err)
        return None



async def has_group_this_event(event_id, group_id):
    query = "SELECT 1 FROM groups_events WHERE event_id = ? AND group_id = ?"
    async with connect(DB_PATH) as conn:
        async with conn.execute(query, (event_id, group_id)) as cursor:
            row = await cursor.fetchone()
            return row is not None


async def link_event_to_groups(event_id: int, group_ids: set):
    """Связывает мероприятие с группами в таблице groups_events."""
    async with connect(DB_PATH) as conn:
        for group_id in group_ids:
            # Команда "INSERT OR IGNORE" гарантирует, что даже если связь уже существует,
            # новая запись не будет создана, и вы не получите ошибку.
            await conn.execute(
                "INSERT OR IGNORE INTO groups_events (group_id, event_id) VALUES (?, ?)",
                (group_id, event_id)
            )
        await conn.commit()


async def add_event(name: str, description: str, location: str = "", image_id: int = -1) -> int | None:
    query = "INSERT INTO events (name, description, location, image_id) VALUES (?, ?, ?, ?)"
    try:
        async with connect(DB_PATH) as conn:
            cursor = await conn.execute(query, (name, description, location, image_id))
            await conn.commit()
            return cursor.lastrowid   # возвращаем ID новой записи
    except Exception as err:
        print("Не удалось добавить Событие:", err)
        return None


async def connect_group_with_event(group_id, event_id):
    query = "INSERT INTO groups_events (group_id, event_id) VALUES (?, ?)"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query, (event_id, group_id)):
                await conn.commit()
                return 200
    except Exception as err:
        print("Не удалось привязать СОбытие к группе:", err)
    finally:
        await conn.close()


async def connect_event_to_all_groups(event_id):
    try:
        list_of_ids = await get_all_groups_id()
        for group_id in list_of_ids:
            code = await connect_group_with_event(group_id, event_id)
    except Exception as err:
        print("Не удалось привязать все группы к одному Событию:", err)


async def update_event(event_id: int, **kwargs):
    """
    Обновляет данные о событии.
    Доступные поля: name, description, location, image_id
    """
    if not kwargs:
        return
    
    fields = []
    values = []
    for key, value in kwargs.items():
        fields.append(f"{key} = ?")
        values.append(value)
    
    values.append(event_id)
    query = f"UPDATE events SET {', '.join(fields)} WHERE id = ?"
    
    try:
        async with connect(DB_PATH) as conn:
            await conn.execute(query, tuple(values))
            await conn.commit()
            return 200
    except Exception as err:
        print(f"Не удалось обновить Событие {event_id}:", err)
        return 500
    finally:
        await conn.close()




