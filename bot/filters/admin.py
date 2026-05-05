# bot/filters/admin.py
from aiogram.filters import BaseFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from bot.database.user import is_user_admin   # ваша функция проверки

class AdminFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return await is_user_admin(message.from_user.id)


class UserFilter(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return not await is_user_admin(message.from_user.id)


class AdminCallBackFilter(BaseFilter):
    async def __call__(self, call: CallbackQuery):
        return await is_user_admin(call.from_user.id)



class NoState(BaseFilter):
    async def __call__(self, message: Message, state: FSMContext) -> bool:
        current_state = await state.get_state()
        return current_state is None