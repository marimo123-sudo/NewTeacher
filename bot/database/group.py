from bot.database.create import *


async def create_group(name: str = "", description: str = ""):
    """
    Создаёт новую группу.
    Если имя не указано (пустая строка), то после создания имя устанавливается равным ID группы.
    Возвращает id созданной группы или None при ошибке.
    """
    try:
        async with connect(DB_PATH) as conn:
            # Вставляем группу с переданными именем и описанием
            cursor = await conn.execute(
                "INSERT INTO groups (name, description) VALUES (?, ?)",
                (name, description)
            )
            group_id = cursor.lastrowid

            # Если имя было пустым – заменяем его на ID группы
            if name == "":
                await conn.execute(
                    "UPDATE groups SET name = ? WHERE id = ?",
                    (str(group_id), group_id)
                )

            # Фиксируем изменения
            await conn.commit()
            return group_id

    except Exception as err:
        print("Не удалось добавить группу:", err)
        return None


from aiosqlite import connect, Row

DB_PATH = "database.db"

async def get_group_info(group_id: int) -> dict | None:
    """
    Возвращает информацию о группе и количество пользователей в ней.
    
    :param group_id: ID группы
    :return: Словарь с полями id, name, description, user_count
             или None, если группа не найдена или произошла ошибка.
    """
    query_group = "SELECT * FROM groups WHERE id = ?"
    query_count = "SELECT COUNT(*) FROM users WHERE group_id = ?"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row

            # Получаем данные группы
            async with conn.execute(query_group, (group_id,)) as cursor:
                row = await cursor.fetchone()
                if row is None:
                    return None  # группа не найдена
                group_dict = dict(row)

            # Получаем количество пользователей
            async with conn.execute(query_count, (group_id,)) as cursor:
                count_row = await cursor.fetchone()
                group_dict['user_count'] = count_row[0] if count_row else 0

            return group_dict

    except Exception as err:
        print(f"Не удалось получить информацию о группе {group_id}: {err}")
        return None


async def get_user_ids_of_group(group_id):
    query = "SELECT id FROM users WHERE group_id = ?"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query, (group_id,)) as cursor:
                raw = await cursor.fetchall()
                list_of_ids = [i[0] for i in raw]
                return list_of_ids
    except Exception as err:
        print("Не удалось получить список id пользователей:", err)
    finally:
        await conn.close()


6
async def update_group(group_id: int, **kwargs):
    """
    Обновляет данные о группе.
    Доступные поля: name, description
    """
    if not kwargs:
        return
    
    fields = []
    values = []
    for key, value in kwargs.items():
        fields.append(f"{key} = ?")
        values.append(value)
    
    values.append(group_id)
    query = f"UPDATE groups SET {', '.join(fields)} WHERE id = ?"
    
    try:
        async with connect(DB_PATH) as conn:
            await conn.execute(query, tuple(values))
            await conn.commit()
            return 200
    except Exception as err:
        print(f"Не удалось обновить Группу {group_id}:", err)
        return 500
    finally:
        await conn.close()


async def get_all_groups_id():
    query = "SELECT id FROM groups"
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query) as cursor:
                raw = await cursor.fetchall()
                return [i[0] for i in raw]
    except Exception as err:
        print("Не удалось получить список всех ID групп:", err)
        return []
    finally:
        await conn.close()


async def delete_group(group_id: int):
    """
    Удаляет группу и отвязывает всех пользователей от неё.
    """
    try:
        async with connect(DB_PATH) as conn:
            # Отвязываем пользователей
            await conn.execute("UPDATE users SET group_id = NULL WHERE group_id = ?", (group_id,))
            # Удаляем связи с событиями
            await conn.execute("DELETE FROM groups_events WHERE group_id = ?", (group_id,))
            # Удаляем саму группу
            await conn.execute("DELETE FROM groups WHERE id = ?", (group_id,))
            await conn.commit()
            return 200
    except Exception as err:
        print(f"Не удалось удалить Группу {group_id}:", err)
        return 500
    finally:
        await conn.close()


async def get_groups_info():
    query = "SELECT * FROM groups"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row
            async with conn.execute(query) as cursor:
                rows = await cursor.fetchall()
                return [dict(r) for r in rows]
    except Exception as err:
        print("Не удалось получить список всех групп:", err)
        return []
    finally:
        await conn.close()



async def get_top_of_users(group_id: int):
    """
    Возвращает топ пользователей из указанной группы по количеству баллов.
    :param group_id: ID группы
    :param limit: количество записей в топе (по умолчанию 10)
    :return: список кортежей (tg_id, name, username, points), отсортированный по убыванию points
    """
    try:

        query = """
            SELECT id, tg_id, name, username, points
            FROM users
            WHERE group_id = ?
            ORDER BY points DESC
        """
        async with connect(DB_PATH) as conn:
            cursor = await conn.execute(query)
            rows = await cursor.fetchall()
            # преобразуем каждую Row в обычный словарь
            users = [dict(row) for row in rows]
            return users
    except Exception as err:
        print("Не удалось Информацию о пользователя группы:", err)
    finally:
        await conn.close()





async def get_groups_info():
    """
    Возвращает список словарей групп (каждый словарь содержит поля id, name, description).
    Использует row_factory для автоматического преобразования строк в объекты Row.
    """
    query = "SELECT * FROM groups"
    try:
        async with connect(DB_PATH) as conn:
            conn.row_factory = Row   # "raw factory" — назначение row_factory
            cursor = await conn.execute(query)
            rows = await cursor.fetchall()
            # преобразуем каждую Row в обычный словарь
            groups = [dict(row) for row in rows]
            return groups
    except Exception as err:
        print("Ошибка при получении групп:", err)
        return []


async def get_all_groups_id():
    query = "SELECT id FROM groups"
    list_of_ids = []
    try:
        async with connect(DB_PATH) as conn:
            async with conn.execute(query) as cursor:
                raw = await conn.execute()
                if raw:
                    for group in raw:
                        list_of_ids.append(group[0])
                    return list_of_ids
                return []
    except Exception as err:
        print("Не удалось поучить список id групп:", err)
    finally:
        await conn.close()