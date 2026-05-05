from bot.database.create import *
from bot.database.user import *
from datetime import datetime
from aiogram import types, Router, Bot
from aiogram.filters import Command
from bot.filters.admin import UserFilter
from aiogram.fsm.context import FSMContext
from bot.states.form import AddUser
from bot.keyboards.user import *


DB_PATH = "database.db"  # укажите ваш путь

router = Router()
router.message.filter(UserFilter())


async def handle_normal_start(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if not await has_user_registered(user_id):
        await message.answer("Добро Пожаловать в проект НОВЫЙ УЧИТЕЛЬ! Для начала напишите ваще ФИО... (При Желании ФИО можно будет изменить)")
        await state.set_state(AddUser.credentials)


@router.message(AddUser.credentials)
async def handle_new_user_credentials(message: types.Message, state: FSMContext):
    credentials = message.text
    await state.set_data(credentials=credentials)
    await message.answer("Отлично! Расскажите о себе (Где учитесь, Сколько Полных лет, Ваши хобби и т.д.)\n\n(При желании биографию можно будет изменить)")
    await state.set_state(AddUser.biography)


@router.message(AddUser.biography)
async def handle_new_user_biography(message: types.Message, state: FSMContext):
    biography = message.text
    await state.set_data(biography=biography)
    await message.answer("Отличная биография. Осталось только указать свой пол", reply_markup=which_gender_reply_btns)
    await state.set_state(AddUser.gender)


@router.message(AddUser.gender)
async def handle_new_user_gender(message: types.Message, state: FSMContext, bot: Bot):
    user_id = message.from_user.id
    username = message.from_user.username

    data = await state.get_data()
    credentials = data.get("credentials")
    biography = data.get("biography")
    gender = message.text
    if gender == "Мужской":
        gender = 1
    elif gender == "Женский":
        gender = 0
    else:
        await message.answer("Некорректный ввод. Выберите свой пол еще раз...", reply_markup=which_gender_reply_btns)
        return
    await state.clear()
    await insert_user(user_id, username, credentials, biography, gender)
    await message.answer("Вы успешно зарегистрировались! Пока что вы не состоите в какой-либо группе. Подождите, пока с вами свяжется Администратор для того чтобы вас туда добавить...")

    # Уведомляем админов
    admins = await get_all_admins_tg_ids()
    notification_text = (
        f"🆕 <b>Новая заявка на регистрацию!</b>\n\n"
        f"<b>ФИО:</b> {credentials}\n"
        f"<b>Username:</b> @{username}\n"
        f"<b>Пол:</b> {'Мужской' if gender == 1 else 'Женский'}\n"
        f"<b>О себе:</b>\n{biography}"
    )
    for admin_id in admins:
        try:
            await bot.send_message(admin_id, notification_text, parse_mode="HTML")
        except Exception as e:
            print(f"Не удалось отправить уведомление админу {admin_id}: {e}")




@router.message(Command("my_points"))
async def cmd_my_points(message: types.Message):
    points = await get_user_points(message.from_user.id)
    await message.answer(f"🏆 Ваше количество баллов: <b>{points}</b>", parse_mode="HTML")


@router.message(Command("my_events"))
async def cmd_my_events(message: types.Message):
    events = await get_user_events(message.from_user.id)
    if not events:
        await message.answer("📅 У вас пока нет запланированных мероприятий.")
        return
    
    text = "📅 <b>Ваши ближайшие мероприятия:</b>\n\n"
    for event in events:
        text += f"🔹 <b>{event['name']}</b>\n📍 {event['location']}\n\n"
    
    await message.answer(text, parse_mode="HTML")


@router.message(Command("help"))
async def cmd_user_help(message: types.Message):
    text = (
        "📋 <b>Доступные команды:</b>\n\n"
        "/start - Главное меню / Регистрация\n"
        "/my_points - Мои баллы\n"
        "/my_events - Мои мероприятия\n"
        "/help - Справка"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(Command("start"))
async def start_with_qr(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await handle_normal_start(message, state)
        return
    
    if not await has_user_registered(user_id):
        await message.answer("Для использования QR-кода вам необходимо сначала зарегистрироваться.")
        await handle_normal_start(message, state)
        return
    payload = args[1]
    if not payload.startswith("qr_"):
        await message.answer("Неизвестная команда.")
        return

    qr_uuid = payload[3:]  # убираем префикс "qr_"

    async with connect(DB_PATH) as conn:
        conn.row_factory = Row

        # 1. Проверяем существование QR и срок действия
        async with conn.execute(
            "SELECT expires_at, point FROM qrcodes WHERE id = ?", (qr_uuid,)
        ) as cursor:
            qr = await cursor.fetchone()
        if not qr:
            await message.answer("❌ Неверный QR-код.")
            return
        if qr['expires_at'] is not None:
            expires_at = datetime.fromisoformat(qr["expires_at"])
            if datetime.now() > expires_at:
                await message.answer("⏰ Срок действия QR-кода истёк.")
                return
        reward = qr["point"]  # количество баллов, указанное при создании

        # 2. Проверяем, не отметился ли уже этот пользователь по данному QR
        async with conn.execute(
            "SELECT 1 FROM qr_marks WHERE qrcode_id = ? AND tg_id = ?",
            (qr_uuid, user_id)
        ) as cursor:
            already = await cursor.fetchone()
        if already:
            await message.answer("⚠️ Вы уже получили балл по этому QR-коду.")
            return

        # 3. Начисляем баллы пользователю (таблица users)
        await conn.execute(
            "UPDATE users SET points = points + ? WHERE tg_id = ?",
            (reward, user_id)
        )
        # 4. Записываем факт отметки
        await conn.execute(
            "INSERT INTO qr_marks (qrcode_id, tg_id) VALUES (?, ?)",
            (qr_uuid, user_id)
        )
        await conn.commit()

        # 5. Получаем обновлённое количество баллов
        async with conn.execute(
            "SELECT points FROM users WHERE tg_id = ?", (user_id,)
        ) as cursor:
            user = await cursor.fetchone()
        total_points = user["points"] if user else reward

    await message.answer(
        f"✅ Отметка засчитана!\n"
        f"➕ Начислено {reward} балл(ов).\n"
        f"🏆 Всего баллов: {total_points}"
    )