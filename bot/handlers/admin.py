# bot/handlers/admin.py
from aiogram import Router, types
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from bot.database.create import get_db_connection   # ваша функция
from bot.database.user import *
from bot.database.group import *
from bot.filters.admin import AdminFilter, NoState
from bot.keyboards.admin import *
import qrcode
from io import BytesIO
from bot.states.form import AddEvent, AddGroup
from aiogram.types import BufferedInputFile
from bot.database.qrcode import create_link
from bot.funces.admin import *


router = Router()
router.message.filter(AdminFilter())


@router.message(Command('create_qr'))
async def handle_qr_command(message: types.Message):
    # 1. Генерируем изображение QR
    qr = qrcode.QRCode(box_size=8, border=2)
    new_uuid, link = await create_link()
    qr.add_data(link)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 2. Сохраняем в буфер памяти
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    # 3. Отправляем как фото
    photo = BufferedInputFile(buffer.getvalue(), filename="qrcode.png")
    await message.answer_photo(photo, caption=link, reply_markup=main_admin_btns)


@router.message(Command('groups'))
async def handle_groups(message: types.Message):
    await message.answer("...", reply_markup=reply_btn_to_add_group)
    group_btns = await get_all_groups_btns()
    groups_count = len(await get_groups_info())
    text = f"На сегодняшний день кол-во групп: {groups_count}"
    await message.answer(text, reply_markup=group_btns)


@router.message(Command("add_group"))
async def handle_new_group(message: types.Message, state: FSMContext):
    await message.answer("Отлично! Давайте добавим новую группу. Напишите название группы (Default=ID группы)\n\n(При желании название можно будет поменять)", reply_markup=adding_group_name_btns)
    await state.set_state(AddGroup.name)
    



@router.message(Command('events'))
async def handle_events(message: types.Message):
    await message.answer("...", reply_markup=reply_btn_to_add_event)
    events_bns = await get_all_events_btns()
    events_count = len(await get_all_events())
    text = f"На сегодняшний день кол-во событий: {events_count}"
    await message.answer(text, reply_markup=events_bns)



@router.message(Command('add_event'))
async def handle_adding_event(message: types.Message, state: FSMContext):
    await state.set_state(AddEvent.name)
    await message.answer("Отлично! Давайте добавим новое Событие! Напишите название События...\n\n(Например 'Посещение школы, Поход в баню и т.д.')", reply_markup=cancel_creating_event)





@router.message(NoState())
async def handle_all_messages(message: Message, state: FSMContext):
    text = message.text
    print(await state.get_state())
    if text == "Все Группы":
        await handle_groups(message)
    elif text == "Создать QR-code":
        await handle_qr_command(message)
    elif text == "Все События":
        await handle_events(message)
    elif text == "Добавить Новую Группу":
        await handle_new_group(message, state)
    elif text == "Добавить Новое Событие":
        await handle_adding_event(message, state)
    elif text == "Главное Меню":
        await send_main_admin_btns(message)
    elif text == "Новые Участники":
        await send_all_groupless_users(message) 
    else:
        await message.answer("Команда не распознана")