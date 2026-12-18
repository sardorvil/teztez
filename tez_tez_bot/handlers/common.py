from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import Config
from db import Database
from keyboards import lang_kb, main_menu_kb
from texts import t

router = Router()


async def get_user_lang(db: Database, tg_id: int) -> str:
    user = await db.get_user(tg_id)
    return (user.get("lang") if user else None) or "ru"


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    await state.clear()
    existing = await db.get_user(message.from_user.id)
    await db.register_user_start(
        message.from_user.id,
        message.from_user.username,
        message.from_user.first_name,
    )
    if not existing:
        await message.answer(t("choose_lang", "ru"), reply_markup=lang_kb())
        return
    lang = existing.get("lang") or "ru"
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("welcome_main", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(F.text.in_({t("btn_lang", "ru"), t("btn_lang", "uz")}))
async def change_language(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    lang = await get_user_lang(db, message.from_user.id)
    await message.answer(t("choose_lang", lang), reply_markup=lang_kb())


@router.callback_query(F.data.startswith("lang:"))
async def on_lang_selected(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    lang = callback.data.split(":", 1)[1]
    await db.upsert_user_lang(callback.from_user.id, lang)
    await state.clear()
    is_admin = await db.is_admin(callback.from_user.id, config.super_admin_id)
    await callback.message.edit_text(t("lang_saved", lang))
    await callback.message.answer(
        t("welcome_main", lang),
        reply_markup=main_menu_kb(lang, is_admin),
    )
    await callback.answer()


@router.message(F.text.in_({t("btn_cancel", "ru"), t("btn_cancel", "uz")}))
async def cancel_action(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    await state.clear()
    lang = await get_user_lang(db, message.from_user.id)
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("cancelled", lang), reply_markup=main_menu_kb(lang, is_admin))
