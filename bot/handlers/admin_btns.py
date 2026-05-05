
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from bot.states.form import ConnectUserToGroup, EditEvent, EditGroup
from bot.filters.admin import AdminCallBackFilter, NoState
from bot.database.event import connect_event_to_all_groups, connect_group_with_event, delete_event, get_event_info, get_all_events
from bot.database.group import delete_group, get_group_info, get_groups_info
from bot.database.user import put_user_into_a_group, get_user_info
from bot.keyboards.admin import *
from bot.funces.admin import *



router = Router()
router.callback_query.filter(AdminCallBackFilter())


@router.callback_query(ConnectUserToGroup.connect)
async def handle_connection(call: CallbackQuery, state: FSMContext):
    data = call.data
    message = call.message
    if "group_" in data:
        group_id = int(data.split("_")[1])
        await state.set_data(group_id=group_id)
        message.edit_reply_markup(reply_markup=confirm_adding_user_to_group)
    elif data == "CancelConnectUser":
        btns = await get_groupless_users_btn()
        await message.edit_reply_markup(reply_markup=btns)
    elif "ConnectUser" == data:
        data = await state.get_data()
        group_id = data['group_id']
        user_id = data['user_id']
        await put_user_into_a_group(user_id, group_id)
        await message.answer(f"Успешно добавили пользователя в группу (id: {group_id})")
        await send_all_groupless_users(message)
        await state.clear()
        await message.delete()



@router.callback_query(NoState())
async def handle_other_btns(call: CallbackQuery, state: FSMContext):
    data = call.data
    message = call.message
    if "GroupsPage" in data:
        page = int(data.split("_")[1])
        btns = await get_all_groups_btns(page=page)
        await message.edit_reply_markup(reply_markup=btns)
    elif "GrouplessPage" in data:
        page = int(data.split("_")[1])
        await send_all_groupless_users(call, page=page)
    elif "groupless_" in data or "user_" in data:
        user_id = int(data.split("_")[1])
        user = await get_user_info(user_id)
        if not user:
            await call.answer("Пользователь не найден")
            return
        
        text = (
            f"👤 <b>Информация о пользователе</b>\n\n"
            f"<b>ФИО:</b> {user['name']}\n"
            f"<b>Username:</b> @{user['username']}\n"
            f"<b>ID:</b> {user['id']}\n"
            f"<b>Пол:</b> {'Мужской' if user['is_male'] else 'Женский'}\n"
            f"<b>Баллы:</b> {user.get('points', 0)}\n\n"
            f"<b>О себе:</b>\n{user['biography']}"
        )
        
        # Если пользователь уже в группе, даем возможность сменить её
        if user.get('group_id'):
            group = await get_group_info(user['group_id'])
            text += f"\n\n<b>Текущая группа:</b> {group['name'] if group else 'Неизвестно'}"
            btns = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔄 Сменить группу", callback_data=f"AddToGroup_{user_id}")],
                [InlineKeyboardButton(text="🗑 Удалить из группы", callback_data=f"RemoveFromGroup_{user_id}")]
            ])
        else:
            btns = await get_grouples_user_btn(user_id)
            
        await message.answer(text, reply_markup=btns)
        await call.answer()
    elif "RemoveFromGroup_" in data:
        user_id = int(data.split("_")[1])
        await put_user_into_a_group(user_id, None)
        await message.answer("Пользователь удален из группы")
        await call.answer()
    elif "AddToGroup_" in data:
        user_id = int(data.split("_")[1])
        await state.set_state(ConnectUserToGroup.connect)
        await state.set_data({"user_id": user_id})
        btns = await get_all_groups_btns()
        await message.answer("Выберите группу, в которую хотите добавить пользователя:", reply_markup=btns)
        await call.answer()
    elif "EditGroupName_" in data:
        group_id = int(data.split("_")[1])
        await state.set_state(EditGroup.name)
        await state.set_data({"group_id": group_id})
        await message.answer("Введите новое название для группы:")
        await call.answer()
    elif "EditGroupDesc_" in data:
        group_id = int(data.split("_")[1])
        await state.set_state(EditGroup.description)
        await state.set_data({"group_id": group_id})
        await message.answer("Введите новое описание для группы:")
        await call.answer()
    elif "EditEventName_" in data:
        event_id = int(data.split("_")[1])
        await state.set_state(EditEvent.name)
        await state.set_data({"event_id": event_id})
        await message.answer("Введите новое название для события:")
        await call.answer()
    elif "EditEventDesc_" in data:
        event_id = int(data.split("_")[1])
        await state.set_state(EditEvent.description)
        await state.set_data({"event_id": event_id})
        await message.answer("Введите новое описание для события:")
        await call.answer()
    elif "EditEventLoc_" in data:
        event_id = int(data.split("_")[1])
        await state.set_state(EditEvent.location)
        await state.set_data({"event_id": event_id})
        await message.answer("Введите новую локацию для события:")
        await call.answer()
    elif "EditEventPhoto_" in data:
        event_id = int(data.split("_")[1])
        await state.set_state(EditEvent.image)
        await state.set_data({"event_id": event_id})
        await message.answer("Пришлите новое фото для события:", reply_markup=skip_photo_kb)
        await call.answer()
    elif "CancelEvent_" in data:
        event_id = int(data.split("_")[1])
        await delete_event(event_id)
        await message.answer("Событие удалено")
        await message.delete()
        await call.answer()
    elif "back_events" in data:
        btns = await get_all_events_btns()
        events_count = len(await get_all_events())
        text = f"На сегодняшний день кол-во событий: {events_count}"
        await message.answer(text, reply_markup=btns)
        await message.delete()
        await call.answer()
    elif "group_" in data:
        group_id = int(data.split("_")[1])
        btns = await get_group_info_btns(group_id)
        group = await get_group_info(group_id)
        text = (
            f"Название группы: {group['name']}\n"
            f"Кол-во Участников: {group['user_count']}\n"
            f"Описание Группы:\n{group['description']}"
        )
        await message.answer(text=text, reply_markup=btns)
        await message.delete()
    elif "event_" in data:
        event_id = int(data.split("_")[1])
        event = await get_event_info(event_id)
        btns = await get_event_info_btns(event_id)
        
        text = (
            f"📢 <b>{event['name']}</b>\n\n"
            f"{event['description']}\n\n"
            f"📍 <b>Место:</b> {event['location']}"
        )
        
        # Проверяем наличие фото (image_id может быть строкой file_id или числом -1/0)
        image_id = event.get('image_id')
        if image_id and image_id != -1 and image_id != 0:
            await message.answer_photo(
                photo=image_id,
                caption=text,
                parse_mode="HTML",
                reply_markup=btns
            )
        else:
            await message.answer(
                text,
                parse_mode="HTML",
                reply_markup=btns
            )
        await call.answer()
    elif "GetGroupUsers_" in data:
        group_id = int(data.split("_")[1])
        await send_group_users(message, group_id)
        # await message.delete()
    elif "back_groups" in data:
        group_btns = await get_all_groups_btns()
        groups_count = len(await get_groups_info())
        text = f"На сегодняшний день кол-во групп: {groups_count}"
        await message.answer(text, reply_markup=group_btns)
        await message.delete()
    elif "PinEventGroup_" in data:
        group_id = int(data.split("_")[1])
        btns = await get_all_events_btns(group_id)
        await message.answer("Какое событие хотите прикрепить к Группе?", reply_markup=btns)
    elif "ConnectEvent_" in data:
        group_id = int(data.split("_")[1])
        event_id = int(data.split("_")[2])
        confirm_btns = await confirm_connection_btns(group_id, event_id)
        await message.edit_reply_markup(reply_markup=confirm_btns)
    elif "ConfirmConnect_" in data:
        group_id = int(data.split("_")[1])
        event_id = int(data.split("_")[2])
        await connect_group_with_event(group_id, event_id)
        # Отправляем событие в группу
        await send_event_to_groups(event_id, [group_id], message.bot)
        await message.answer(f"Событие привязано и отправлено в группу")
        
        # Показываем настройки группы снова
        group = await get_group_info(group_id)
        btns = await get_group_info_btns(group_id)
        text = (
            f"Название группы: {group['name']}\n"
            f"Кол-во Участников: {group['user_count']}\n"
            f"Описание Группы:\n{group['description']}"
        )
        await message.answer(text=text, reply_markup=btns)
        await message.delete()
    elif "CancelConnect_" in data:
        group_id = int(data.split("_")[1])
        btns = await get_all_events_btns(group_id)
        await message.edit_reply_markup(reply_markup=btns)

    else:
        await call.answer("Неизвестная команда")


        
        

