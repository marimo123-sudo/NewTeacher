# bot/handlers/start.py
from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from bot.filters.admin import AdminFilter
from bot.database.create import get_db_connection   # ваша функция
from bot.database.user import *
from bot.keyboards.admin import main_admin_btns

router = Router()   # роутер для этой группы хендлеров


@router.message(Command("start"), AdminFilter())
async def start_admin(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Добрый день, Администратор!", reply_markup=main_admin_btns)


@router.message(Command("help"), AdminFilter())
async def cmd_help(message: types.Message):
    text = (
        "🛠 <b>Панель администратора</b>\n\n"
        "📋 <b>Доступные команды:</b>\n"
        "/start - Главное меню\n"
        "/help - Окно помощи\n"
        "/groups - Список групп\n"
        "/events - Список событий\n"
        "/add_group - Добавить группу\n"
        "/add_event - Добавить событие\n"
        "/create_qr - Создать QR-код\n\n"
        "💡 <i>Вы также можете использовать кнопки нижнего меню для навигации.</i>"
    )
    await message.answer(text, parse_mode="HTML")
    # else:
    #     text = (
    #         "📋 Доступные команды:\n"
    #         "/start - регистрация\n"
    #         "/help - окно помощи\n"
    #         "/my_points - мои баллы\n"
    #         "/my_events - список всех предстоящих мероприятий\n"
    #     )