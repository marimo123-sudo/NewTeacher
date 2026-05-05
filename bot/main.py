#!/usr/bin/env python3
# bot/main.py

import asyncio
import logging
import sys
from os import getenv

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv

# Импорты из вашего проекта
from bot.database.create import create_tables   # функция инициализации БД
from bot.handlers import start, admin, event_callback_handler, event_handlers, admin_btns, user, add_group, edit_handlers   # ваши роутеры
from bot.filters.admin import AdminFilter   # если используете фильтр

# Настройка логирования
logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()
BOT_TOKEN = getenv("BOT_TOKEN")
if not BOT_TOKEN:
    logger.error("BOT_TOKEN не найден в .env")
    sys.exit(1)

async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    logger.info("Инициализация базы данных...")
    await create_tables()   # создаём таблицы
    logger.info("База данных готова")

async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    logger.info("Бот остановлен")

async def main():
    # Настройка бота с новыми свойствами (aiogram 3.x)
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()

    # Регистрация глобальных фильтров (если нужно)
    # Например, чтобы AdminFilter был доступен везде:
    # dp.message.filter(AdminFilter)  # осторожно, отфильтрует все сообщения для не-админов!

    # Регистрация роутеров хендлеров
    dp.include_router(start.router)   # команды /start, /help
    dp.include_router(event_handlers.router)
    dp.include_router(event_callback_handler.router)
    dp.include_router(admin_btns.router)
    dp.include_router(add_group.router)
    dp.include_router(edit_handlers.router)
    dp.include_router(user.router)
    dp.include_router(admin.router)   # админ-команды

    # Регистрация событий запуска/остановки
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Запуск поллинга
    logger.info("Бот запущен")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен вручную")