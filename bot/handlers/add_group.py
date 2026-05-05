from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from bot.keyboards.admin import *
from bot.database.event import add_event, link_event_to_groups
from bot.database.group import get_groups_info, create_group
from bot.states.form import AddGroup
from bot.filters.admin import AdminFilter
from bot.funces.admin import send_main_admin_btns
import asyncio



router = Router()
router.message.filter(AdminFilter())



@router.message(AddGroup.name)
async def handle_new_group_name(message: Message, state: FSMContext):
    name = message.text
    if name == "Назад":
        await state.clear()
        await send_main_admin_btns(message)
        return
    if name == "Без Названия":
        name = ""
    await state.update_data(name=name)
    await message.answer("Хорошо! Теперь отправьте Описание (Описание при желании можно будет поменять)", reply_markup=adding_group_description_btns)
    await state.set_state(AddGroup.description)


@router.message(AddGroup.description)
async def handle_new_group_description(message: Message, state: FSMContext):
    description = message.text
    if description == "Без Описания":
        description = ""
    name = (await state.get_data())['name']
    await create_group(name, description)
    await message.answer("Отлично! Группа была создана! Но в ней пока что нет пользователей.\
                         \n\n(Чтобы Добавить туда новых пользователей нажмите на 'Новые Пользователи' в Главном меню. " \
                         "Там вы сможете добавлять новых участников в группы. Если хотите поменять группу пользователя " \
                         "то зайдите у группу где находиться участник, выберите его и в настройкха пользователя нажмите " \
                         "'Изменить группу')")
    await asyncio.sleep(2)
    await state.clear()
    await send_main_admin_btns(message)
        
    