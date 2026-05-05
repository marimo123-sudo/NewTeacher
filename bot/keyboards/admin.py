from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from bot.database.event import *
from bot.database.user import *


cancel_creating_event = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Назад")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


skip_photo_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📷 Без фото")]],
    resize_keyboard=True,
    one_time_keyboard=True
)

confirm_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Да, всё верно", callback_data="confirm_yes")],
    [InlineKeyboardButton(text="❌ Нет, нужно исправить", callback_data="confirm_no")]
])

edit_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📝 Название", callback_data="edit_name")],
    [InlineKeyboardButton(text="📄 Описание", callback_data="edit_description")],
    [InlineKeyboardButton(text="📍 Локацию", callback_data="edit_location")],
    [InlineKeyboardButton(text="🖼 Фото", callback_data="edit_photo")]
])


adding_group_name_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Без Названия")],
        [KeyboardButton(text="Назад")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True,
    input_field_placeholder="Введите название новой группы"
)


confirm_adding_user_to_group = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Подтвердить", callback_data="ConnectUser")],
    [InlineKeyboardButton(text="❌ Отмена", callback_data="CancelConnectUser")]
])


reply_btn_to_add_group = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Добавить Новую Группу")],
        [KeyboardButton(text="Главное Меню")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


reply_btn_to_add_event = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Добавить Новое Событие")],
        [KeyboardButton(text="Главное Меню")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


adding_group_description_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Без Описания")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True,
    input_field_placeholder="Введите описание новой группы"
)


which_gender_reply_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Мужской")],
        [KeyboardButton(text="Женский")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


main_admin_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Все Группы"), KeyboardButton(text="Все События")],
        [KeyboardButton(text="Создать QR-code")],
        [KeyboardButton(text="Новые Участники")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)


async def get_grouples_user_btn(user_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Добавить в группу", callback_data=f"AddToGroup_{user_id}")]
    ])
    


async def get_groupless_users_btn(page: int = 1, per_page: int = 8):
    list_of_groupless_people = await get_list_of_groupless_people()
    if not list_of_groupless_people:
        return InlineKeyboardMarkup(inline_keyboard=[])

    total_pages = (len(list_of_groupless_people) + per_page - 1) // per_page
    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    current_users = list_of_groupless_people[start:start + per_page]

    inline_keyboard = []
    for user in current_users:
        text = f"{user['name']} | id: {user['id']}"
        inline_keyboard.append(
            [InlineKeyboardButton(text=text, callback_data=f"groupless_{user['id']}")]
        )

    # Кнопки навигации
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"GrouplessPage_{page - 1}"))
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"GrouplessPage_{page + 1}"))
    if nav_buttons:
        inline_keyboard.append(nav_buttons)

    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)


async def get_all_groups_btns(page: int = 1, per_page: int = 8):
    groups = await get_groups_info()
    if not groups:
        return InlineKeyboardMarkup(inline_keyboard=[])

    total_pages = (len(groups) + per_page - 1) // per_page
    page = max(1, min(page, total_pages))  # ограничиваем страницу

    start = (page - 1) * per_page
    current_groups = groups[start:start + per_page]

    keyboard = []
    for group in current_groups:
        group_id = group['id']
        group_name = group['name']
        button_text = f"{group_name} (id:{group_id})"
        keyboard.append([InlineKeyboardButton(text=button_text, callback_data=f"group_{group_id}")])

    # Кнопки навигации
    nav_buttons = []
    if page > 1:
        nav_buttons.append(InlineKeyboardButton(text="Назад", callback_data=f"GroupsPage_{page - 1}"))
    if page < total_pages:
        nav_buttons.append(InlineKeyboardButton(text="Дальше", callback_data=f"GroupsPage_{page + 1}"))
    if nav_buttons:
        keyboard.append(nav_buttons)

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


async def build_groups_keyboard(selected_groups: list) -> InlineKeyboardMarkup:
    """
    Строит клавиатуру со списком всех групп.
    Для групп в selected_groups добавляет ✅ в текст.
    Внизу кнопки: "Выбрать все" и "Подтвердить".
    """
    groups = await get_groups_info()   # список словарей [{'id': 1, 'name': 'ИВТ-21'}, ...]
    keyboard = []
    for group in groups:
        group_id = group['id']
        group_name = group['name']
        # Ставим галочку, если группа выбрана
        mark = " ✅" if group_id in selected_groups else ""
        button_text = f"{group_name} (id:{group_id}){mark}"
        keyboard.append([InlineKeyboardButton(text=button_text, callback_data=f"SelectGroup_{group_id}")])
    
    # Добавляем две нижние кнопки
    keyboard.append([
        InlineKeyboardButton(text="✅ Выбрать все", callback_data="select_all"),
        InlineKeyboardButton(text="❌ Очистить всё", callback_data="clear_all")
    ])
    keyboard.append([InlineKeyboardButton(text="💾 Подтвердить выбор", callback_data="confirm_groups")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


async def get_groups_to_go_to_event(event_id, list_of_groups):
    inline_btns = [
        [InlineKeyboardButton(text="Позвать на мероприятие все группы", callback_data=f"connect_{event_id}_all")]
    ]
    for group in list_of_groups:
        inline_btns.append([
            InlineKeyboardButton(text=f"ID {group["id"]} | Назв. {group["name"]}")
        ])
    return InlineKeyboardMarkup(inline_keyboard=inline_btns)


async def get_group_info_btns(group_id):
    inline_btns = [
        [InlineKeyboardButton(text="👥 Список пользователей", callback_data=f"GetGroupUsers_{group_id}")],
        [InlineKeyboardButton(text="📌 Прикрепить Событие", callback_data=f"PinEventGroup_{group_id}")],
        [InlineKeyboardButton(text="📝 Изменить Название", callback_data=f"EditGroupName_{group_id}")],
        [InlineKeyboardButton(text="📄 Изменить Описание", callback_data=f"EditGroupDesc_{group_id}")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back_groups")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=inline_btns)


async def get_all_events_btns(group_id=-1):
    inline_keyboard = []
    events = await get_all_events()
    if group_id == -1:
        for event in events:
            inline_keyboard.append([
                InlineKeyboardButton(text=f"ID {event['id']} | {event['name']}", callback_data=f"event_{event['id']}")
            ])
    else:
        for event in events:
            # Используем функцию из базы данных для проверки
            if not await has_group_this_event(event['id'], group_id):
                inline_keyboard.append([
                    InlineKeyboardButton(
                        text=f"ID {event['id']} | {event['name']}", 
                        callback_data=f"ConnectEvent_{group_id}_{event['id']}"
                    )
                ])
                    
    return InlineKeyboardMarkup(inline_keyboard=inline_keyboard)


async def confirm_connection_btns(group_id, event_id):
    inline_btns = [
        [InlineKeyboardButton(text="Подтвердить", callback_data=f"ConfirmConnect_{group_id}_{event_id}")],
        [InlineKeyboardButton(text="Назад", callback_data=f"CancelConnect_{group_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=inline_btns)


async def get_event_info_btns(event_id):
    inline_btns = [
        [InlineKeyboardButton(text="📝 Изменить Название", callback_data=f"EditEventName_{event_id}")],
        [InlineKeyboardButton(text="📄 Изменить Описание", callback_data=f"EditEventDesc_{event_id}")],
        [InlineKeyboardButton(text="📍 Изменить Локацию", callback_data=f"EditEventLoc_{event_id}")],
        [InlineKeyboardButton(text="🖼 Изменить Фото", callback_data=f"EditEventPhoto_{event_id}")],
        [InlineKeyboardButton(text="🗑 Удалить Событие", callback_data=f"CancelEvent_{event_id}")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back_events")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=inline_btns)


