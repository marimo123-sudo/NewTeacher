from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from bot.database.event import *


which_gender_reply_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Мужской")],
        [KeyboardButton(text="Женский")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)

main_user_btns = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="Моя Группа"), KeyboardButton(text="Мои События")],
        [KeyboardButton(text="Обратная Связь"), KeyboardButton(text="Стипендия")]
    ],
    resize_keyboard=True,
    one_time_keyboard=True
)