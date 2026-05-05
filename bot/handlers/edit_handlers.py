from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from bot.states.form import EditEvent, EditGroup
from bot.database.event import update_event, get_event_info
from bot.database.group import update_group, get_group_info
from bot.keyboards.admin import get_event_info_btns, get_group_info_btns
from bot.filters.admin import AdminFilter

router = Router()
router.message.filter(AdminFilter())

# --- Редактирование События ---

@router.message(EditEvent.name)
async def process_edit_event_name(message: Message, state: FSMContext):
    data = await state.get_data()
    event_id = data['event_id']
    new_name = message.text
    await update_event(event_id, name=new_name)
    await message.answer(f"Название события успешно изменено на: {new_name}")
    await state.clear()
    
    # Показываем обновленную инфу
    event = await get_event_info(event_id)
    btns = await get_event_info_btns(event_id)
    text = (
        f"📢 <b>{event['name']}</b>\n\n"
        f"{event['description']}\n\n"
        f"📍 <b>Место:</b> {event['location']}"
    )
    await message.answer(text, reply_markup=btns, parse_mode="HTML")


@router.message(EditEvent.description)
async def process_edit_event_desc(message: Message, state: FSMContext):
    data = await state.get_data()
    event_id = data['event_id']
    new_desc = message.text
    await update_event(event_id, description=new_desc)
    await message.answer("Описание события успешно изменено")
    await state.clear()
    
    event = await get_event_info(event_id)
    btns = await get_event_info_btns(event_id)
    text = (
        f"📢 <b>{event['name']}</b>\n\n"
        f"{event['description']}\n\n"
        f"📍 <b>Место:</b> {event['location']}"
    )
    await message.answer(text, reply_markup=btns, parse_mode="HTML")


@router.message(EditEvent.location)
async def process_edit_event_loc(message: Message, state: FSMContext):
    data = await state.get_data()
    event_id = data['event_id']
    new_loc = message.text
    await update_event(event_id, location=new_loc)
    await message.answer(f"Локация события успешно изменена на: {new_loc}")
    await state.clear()
    
    event = await get_event_info(event_id)
    btns = await get_event_info_btns(event_id)
    text = (
        f"📢 <b>{event['name']}</b>\n\n"
        f"{event['description']}\n\n"
        f"📍 <b>Место:</b> {event['location']}"
    )
    await message.answer(text, reply_markup=btns, parse_mode="HTML")


@router.message(EditEvent.image, F.photo)
async def process_edit_event_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    event_id = data['event_id']
    file_id = message.photo[-1].file_id
    await update_event(event_id, image_id=file_id)
    await message.answer("Фото события успешно изменено")
    await state.clear()
    
    event = await get_event_info(event_id)
    btns = await get_event_info_btns(event_id)
    text = (
        f"📢 <b>{event['name']}</b>\n\n"
        f"{event['description']}\n\n"
        f"📍 <b>Место:</b> {event['location']}"
    )
    await message.answer_photo(photo=file_id, caption=text, reply_markup=btns, parse_mode="HTML")


@router.message(EditEvent.image, F.text == "📷 Без фото")
async def process_edit_event_no_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    event_id = data['event_id']
    await update_event(event_id, image_id=None)
    await message.answer("Фото события успешно удалено")
    await state.clear()
    
    event = await get_event_info(event_id)
    btns = await get_event_info_btns(event_id)
    text = (
        f"📢 <b>{event['name']}</b>\n\n"
        f"{event['description']}\n\n"
        f"📍 <b>Место:</b> {event['location']}"
    )
    await message.answer(text, reply_markup=btns, parse_mode="HTML")


# --- Редактирование Группы ---

@router.message(EditGroup.name)
async def process_edit_group_name(message: Message, state: FSMContext):
    data = await state.get_data()
    group_id = data['group_id']
    new_name = message.text
    await update_group(group_id, name=new_name)
    await message.answer(f"Название группы успешно изменено на: {new_name}")
    await state.clear()
    
    group = await get_group_info(group_id)
    btns = await get_group_info_btns(group_id)
    text = (
        f"Название группы: {group['name']}\n"
        f"Кол-во Участников: {group['user_count']}\n"
        f"Описание Группы:\n{group['description']}"
    )
    await message.answer(text, reply_markup=btns)


@router.message(EditGroup.description)
async def process_edit_group_desc(message: Message, state: FSMContext):
    data = await state.get_data()
    group_id = data['group_id']
    new_desc = message.text
    await update_group(group_id, description=new_desc)
    await message.answer("Описание группы успешно изменено")
    await state.clear()
    
    group = await get_group_info(group_id)
    btns = await get_group_info_btns(group_id)
    text = (
        f"Название группы: {group['name']}\n"
        f"Кол-во Участников: {group['user_count']}\n"
        f"Описание Группы:\n{group['description']}"
    )
    await message.answer(text, reply_markup=btns)
