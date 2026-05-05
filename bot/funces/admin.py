from bot.database.user import *
from aiogram.types import Message, CallbackQuery
from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from bot.keyboards.admin import main_admin_btns, get_groupless_users_btn
import logging
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest


async def send_group_users(message: Message, group_id, page: int = 1, per_page: int = 8):
    users = await get_group_users(group_id)
    user_count = len(users)
    total_pages = (user_count + per_page - 1) // per_page if user_count > 0 else 1
    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    current_users = users[start:start + per_page]

    keyboard = []
    for user in current_users:
        user_name = user['name']
        user_username = user['username']
        user_id = user['id']
        button_text = f"ID: {user_id} | {user_name} | @{user_username}"
        keyboard.append([InlineKeyboardButton(text=button_text, callback_data=f"user_{user_id}")])

    # Кнопки навигации
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="Назад", callback_data=f"group_users_{group_id}_{page-1}"))
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="Дальше", callback_data=f"group_users_{group_id}_{page+1}"))
    if nav_buttons:
        keyboard.append(nav_buttons)

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)
    await message.answer(
        f"Кол-во участников в группе: {user_count}. Страница {page} из {total_pages}",
        reply_markup=markup
    )


async def send_main_admin_btns(message: Message):
    await message.answer(text="Главное Меню:", reply_markup=main_admin_btns)




async def send_event_to_groups(event_id: int, group_ids: list[int], bot: Bot):
    """
    Отправляет сообщение о событии во все указанные группы.
    
    :param event_id: id события в таблице events
    :param group_ids: список telegram chat_id групп, куда отправлять
    :param bot: экземпляр Bot для отправки сообщений
    """
    # Получаем данные о событии из БД
    conn = await get_db_connection()
    try:
        async with conn.execute(
            "SELECT name, description, location, image_id FROM events WHERE id = ?",
            (event_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                logging.error(f"Событие с id {event_id} не найдено")
                return
            name, description, location, image_id = row
    finally:
        await conn.close()
    
    # Формируем текст сообщения
    text = (
        f"📢 <b>{name}</b>\n\n"
        f"{description}\n\n"
        f"📍 <b>Место:</b> {location}"
    )
    
    # Отправляем в каждую группу
    for chat_id in group_ids:
        try:
            if image_id:
                # Предполагаем, что image_id - это file_id (строка) уже загруженного фото
                # Если это ID из другой таблицы, нужно сначала получить file_id
                await bot.send_photo(
                    chat_id=chat_id,
                    photo=image_id,
                    caption=text,
                    parse_mode="HTML"
                )
            else:
                await bot.send_message(
                    chat_id=chat_id,
                    text=text,
                    parse_mode="HTML"
                )
            logging.info(f"Событие {event_id} отправлено в группу {chat_id}")
        except TelegramForbiddenError:
            logging.warning(f"Бот заблокирован или не является участником группы {chat_id}")
        except TelegramBadRequest as e:
            logging.error(f"Ошибка отправки в группу {chat_id}: {e}")
        except Exception as e:
            logging.error(f"Неизвестная ошибка при отправке в {chat_id}: {e}")



async def send_all_groupless_users(event, page: int = 1):
    """
    Отправляет список пользователей без группы.
    event может быть Message или CallbackQuery.
    """
    btns = await get_groupless_users_btn(page=page)
    groupless_users = await get_list_of_groupless_people()
    groupless_users_count = len(groupless_users)
    
    if groupless_users_count == 0:
        if isinstance(event, Message):
            await event.answer("На данный момент заявок на вступление в проект нет...", reply_markup=main_admin_btns)
        elif isinstance(event, CallbackQuery):
            await event.message.answer("На данный момент заявок на вступление в проект нет...")
            await event.answer()
        return
    
    total_pages = (groupless_users_count + 7) // 8  # 8 пользователей на страницу
    text = f"Кол-во заявок: {groupless_users_count}\nСтраница {page} из {total_pages}"
    
    if isinstance(event, Message):
        await event.answer(text, reply_markup=btns)
    elif isinstance(event, CallbackQuery):
        await event.message.edit_text(text, reply_markup=btns)
        await event.answer()