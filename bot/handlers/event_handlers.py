from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.keyboards.admin import skip_photo_kb, confirm_kb, edit_kb, get_groups_to_go_to_event, build_groups_keyboard, main_admin_btns
from bot.database.event import add_event, link_event_to_groups
from bot.database.group import get_groups_info
from bot.states.form import AddEvent
from bot.filters.admin import AdminFilter, AdminCallBackFilter
from bot.funces.admin import send_event_to_groups, send_main_admin_btns


router = Router()
router.message(AdminFilter(), AdminCallBackFilter())



# ----- НАЗВАНИЕ -----
@router.message(AddEvent.name)
async def process_name(message: Message, state: FSMContext):
    name = message.text
    await state.update_data(name=name)
    data = await state.get_data()
    # Если есть поле description, значит это редактирование из confirm
    if "description" in data:
        await show_confirmation(message, state)
    else:
        if name == "Назад":
            await send_main_admin_btns(message)
            await state.clear()
            return
        await state.set_state(AddEvent.description)
        await message.answer("Теперь описание (Кто будет вести мероприятие, В какой форме лучше придти на мероприятие, Будут ли печеньки и т.д.):")

# ----- ОПИСАНИЕ -----
@router.message(AddEvent.description)
async def process_description(message: Message, state: FSMContext):
    desc = message.text
    await state.update_data(description=desc)
    data = await state.get_data()
    if "location" in data:
        await show_confirmation(message, state)
    else:
        await state.set_state(AddEvent.location)
        await message.answer("Место проведения:")

# ----- ЛОКАЦИЯ -----
@router.message(AddEvent.location)
async def process_location(message: Message, state: FSMContext):
    loc = message.text
    await state.update_data(location=loc)
    data = await state.get_data()
    if "photo_file_id" in data or "skip_photo" in data:
        await show_confirmation(message, state)
    else:
        await state.set_state(AddEvent.image)
        await message.answer(
            "Пришлите фото или нажмите 'Без фото'",
            reply_markup=skip_photo_kb
        )

# ----- ФОТО (приняли фото) -----
@router.message(AddEvent.image, F.photo)
async def process_image_photo(message: Message, state: FSMContext):
    file_id = message.photo[-1].file_id
    await state.update_data(photo_file_id=file_id)
    await show_confirmation(message, state)

# ----- ФОТО (нажал "Без фото") -----
@router.message(AddEvent.image, F.text == "📷 Без фото")
async def process_image_skip(message: Message, state: FSMContext):
    await state.update_data(photo_file_id=None, skip_photo=True)
    await show_confirmation(message, state)

# ----- НЕВЕРНЫЙ ВВОД В СОСТОЯНИИ image -----
@router.message(AddEvent.image)
async def process_image_invalid(message: Message):
    await message.answer("Отправьте фото или нажмите кнопку 'Без фото'.")

# ----- ФУНКЦИЯ ПОКАЗА ПРЕДПРОСМОТРА И ПЕРЕХОД В confirm -----
async def show_confirmation(message: Message, state: FSMContext):
    data = await state.get_data()
    text = (
        f"📢 <b>{data['name']}</b>\n\n"
        f"{data['description']}\n\n"
        f"📍 <b>Место:</b> {data['location']}"
    )
    if data.get("photo_file_id"):
        await message.answer_photo(
            photo=data["photo_file_id"],
            caption=text,
            parse_mode="HTML"
        )
    else:
        await message.answer(text, parse_mode="HTML")
    await message.answer("Всё правильно?", reply_markup=confirm_kb)
    await state.set_state(AddEvent.confirm)


# ----- ПОДТВЕРЖДЕНИЕ (ДА) -----
@router.callback_query(AddEvent.confirm, F.data == "confirm_yes")
async def confirm_yes(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    event_id = await add_event(
        name=data['name'],
        description=data['description'],
        location=data['location'],
        image_id=data.get('photo_file_id')
    )
    await callback.message.edit_reply_markup()  # убрать inline-кнопки
    # Вместо отправки клавиатуры, переходим в состояние выбора групп
    await enter_group_selection(callback.message, state, event_id)
    await callback.answer()




# ----- ПОДТВЕРЖДЕНИЕ (НЕТ) -----
@router.callback_query(AddEvent.confirm, F.data == "confirm_no")
async def confirm_no(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_reply_markup()
    await callback.message.answer("Что именно изменить?", reply_markup=edit_kb)
    await callback.answer()



async def get_all_group_ids():
    groups = await get_groups_info()
    return {g['id'] for g in groups}



async def enter_group_selection(message: Message, state: FSMContext, event_id: int):
    await state.update_data(event_id=event_id, selected_groups=[])   # вместо set()
    await state.set_state(AddEvent.group_selection)
    keyboard = await build_groups_keyboard([])
    await message.answer("Выберите группы:", reply_markup=keyboard)


@router.callback_query(AddEvent.group_selection, F.data.startswith("SelectGroup_"))
async def process_group_toggle(callback: CallbackQuery, state: FSMContext):
    group_id = int(callback.data.split("_")[1])
    data = await state.get_data()
    selected: list = data.get("selected_groups", [])   # теперь список
    
    if group_id in selected:
        selected.remove(group_id)
    else:
        selected.append(group_id)   # добавляем в список
    
    await state.update_data(selected_groups=selected)
    keyboard = await build_groups_keyboard(selected)
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer()



# Обработчик "Выбрать все"
@router.callback_query(AddEvent.group_selection, F.data == "select_all")
async def process_select_all(callback: CallbackQuery, state: FSMContext):
    all_group_ids = await get_all_group_ids()
    await state.update_data(selected_groups=all_group_ids)
    keyboard = await build_groups_keyboard(all_group_ids)
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer("Выбраны все группы")

# Обработчик "Очистить всё"
@router.callback_query(AddEvent.group_selection, F.data == "clear_all")
async def process_clear_all(callback: CallbackQuery, state: FSMContext):
    await state.update_data(selected_groups=list())
    keyboard = await build_groups_keyboard(list())
    await callback.message.edit_reply_markup(reply_markup=keyboard)
    await callback.answer("Выбор очищен")

# Обработчик подтверждения
@router.callback_query(AddEvent.group_selection, F.data == "confirm_groups")
async def process_confirm_groups(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    event_id = data.get("event_id")
    selected_groups = data.get("selected_groups", list())
    
    if not selected_groups:
        await callback.answer("Не выбрано ни одной группы!", show_alert=True)
        return
    
    # Сохраняем связи в таблицу groups_events
    await link_event_to_groups(event_id, selected_groups)
    await send_event_to_groups(event_id, selected_groups, callback.message.bot)
    await callback.message.edit_reply_markup()  # убираем кнопки
    await callback.message.answer(f"✅ Мероприятие привязано к {len(selected_groups)} группам.", reply_markup=main_admin_btns)
    await state.clear()
    await callback.answer()