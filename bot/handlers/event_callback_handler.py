from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import StateFilter
from bot.handlers.event_handlers import AddEvent
from bot.keyboards.admin import skip_photo_kb

router = Router()

@router.callback_query(F.data == "edit_name", StateFilter(AddEvent.confirm))
async def edit_name(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddEvent.name)
    await callback.message.answer("Введите новое название:")
    await callback.answer()
    await callback.message.delete()

@router.callback_query(F.data == "edit_description", StateFilter(AddEvent.confirm))
async def edit_description(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddEvent.description)
    await callback.message.answer("Введите новое описание:")
    await callback.answer()
    await callback.message.delete()

@router.callback_query(F.data == "edit_location", StateFilter(AddEvent.confirm))
async def edit_location(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddEvent.location)
    await callback.message.answer("Введите новое место:")
    await callback.answer()
    await callback.message.delete()


@router.callback_query(F.data == "edit_photo", StateFilter(AddEvent.confirm))
async def edit_photo(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AddEvent.image)
    await callback.message.answer(
        "Пришлите новое фото или нажмите 'Без фото'",
        reply_markup=skip_photo_kb
    )
    await callback.answer()
    await callback.message.delete()


