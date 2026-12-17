import re
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Config
from db import Database
from keyboards import cancel_kb, location_kb, main_menu_kb, phone_kb, profile_kb, skip_or_cancel_kb
from texts import t

router = Router()

CANCEL_TEXTS = {t("btn_cancel", "ru"), t("btn_cancel", "uz")}
SKIP_TEXTS = {t("btn_skip", "ru"), t("btn_skip", "uz")}


class RegState(StatesGroup):
    client_id = State()
    phone = State()
    location = State()
    address_note = State()


class EditState(StatesGroup):
    client_id = State()
    phone = State()
    location = State()
    address_note = State()


def is_profile_complete(user: dict | None) -> bool:
    if not user:
        return False
    has_address = (
        user.get("latitude") is not None and user.get("longitude") is not None
    ) or bool(user.get("address_note"))
    return bool(user.get("client_id")) and bool(user.get("phone")) and has_address


def normalize_phone(raw: str) -> str | None:
    digits = re.sub(r"\D", "", raw or "")
    if 7 <= len(digits) <= 15:
        return f"+{digits}"
    return None


def format_profile_text(user: dict, lang: str) -> str:
    has_gps = user.get("latitude") is not None and user.get("longitude") is not None
    loc_info = t("loc_present", lang) if has_gps else t("loc_absent", lang)
    note = user.get("address_note") or t("note_absent", lang)
    return t(
        "profile_view",
        lang,
        client_id=user.get("client_id") or "-",
        phone=user.get("phone") or "-",
        location_info=loc_info,
        address_note=note,
    )


async def start_registration(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(RegState.client_id)
    await message.answer(t("need_profile", lang))
    await message.answer(t("ask_client_id", lang), reply_markup=cancel_kb(lang))


@router.message(F.text.in_({t("btn_profile", "ru"), t("btn_profile", "uz")}))
async def show_profile(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if not is_profile_complete(user):
        await start_registration(message, state, lang)
        return
    await message.answer(format_profile_text(user, lang), reply_markup=profile_kb(lang))


# --- Registration FSM ---
@router.message(RegState.client_id, F.text)
async def reg_client_id(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    cid = message.text.strip()
    if cid in CANCEL_TEXTS:
        return
    if not (2 <= len(cid) <= 40):
        await message.answer(t("invalid_client_id", lang))
        return
    await state.update_data(client_id=cid)
    await state.set_state(RegState.phone)
    await message.answer(t("ask_phone", lang), reply_markup=phone_kb(lang))


@router.message(RegState.phone, F.contact)
async def reg_phone_contact(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    phone = normalize_phone(message.contact.phone_number)
    if not phone:
        await message.answer(t("invalid_phone", lang))
        return
    await state.update_data(phone=phone)
    await state.set_state(RegState.location)
    await message.answer(t("ask_location", lang), reply_markup=location_kb(lang))


@router.message(RegState.phone, F.text)
async def reg_phone_text(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if message.text.strip() in CANCEL_TEXTS:
        return
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(t("invalid_phone", lang))
        return
    await state.update_data(phone=phone)
    await state.set_state(RegState.location)
    await message.answer(t("ask_location", lang), reply_markup=location_kb(lang))


@router.message(RegState.location, F.location)
async def reg_location_pin(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    await state.update_data(
        latitude=message.location.latitude,
        longitude=message.location.longitude,
        address_note=None,
    )
    await state.set_state(RegState.address_note)
    await message.answer(t("ask_address_note", lang), reply_markup=skip_or_cancel_kb(lang))


@router.message(RegState.location, F.text)
async def reg_location_text(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    note = message.text.strip()
    if note in CANCEL_TEXTS:
        return
    data = await state.get_data()
    await db.save_profile(
        tg_id=message.from_user.id,
        client_id=data["client_id"],
        phone=data["phone"],
        latitude=None,
        longitude=None,
        address_note=note,
    )
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))
    updated = await db.get_user(message.from_user.id)
    await message.answer(format_profile_text(updated, lang), reply_markup=profile_kb(lang))


@router.message(RegState.address_note, F.text)
async def reg_address_note(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    raw = message.text.strip()
    if raw in CANCEL_TEXTS:
        return
    note = None if raw in SKIP_TEXTS else raw
    data = await state.get_data()
    await db.save_profile(
        tg_id=message.from_user.id,
        client_id=data["client_id"],
        phone=data["phone"],
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        address_note=note,
    )
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))
    updated = await db.get_user(message.from_user.id)
    await message.answer(format_profile_text(updated, lang), reply_markup=profile_kb(lang))


# --- Edit single profile fields ---
@router.callback_query(F.data.startswith("prof:"))
async def on_edit_field(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    field = callback.data.split(":", 1)[1]
    user = await db.get_user(callback.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if field == "id":
        await state.set_state(EditState.client_id)
        await callback.message.answer(t("ask_client_id", lang), reply_markup=cancel_kb(lang))
    elif field == "phone":
        await state.set_state(EditState.phone)
        await callback.message.answer(t("ask_phone", lang), reply_markup=phone_kb(lang))
    elif field == "loc":
        await state.set_state(EditState.location)
        await callback.message.answer(t("ask_location", lang), reply_markup=location_kb(lang))
    elif field == "note":
        await state.set_state(EditState.address_note)
        await callback.message.answer(t("ask_address_note", lang), reply_markup=skip_or_cancel_kb(lang))
    await callback.answer()


@router.message(EditState.client_id, F.text)
async def edit_client_id(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    cid = message.text.strip()
    if cid in CANCEL_TEXTS:
        return
    if not (2 <= len(cid) <= 40):
        await message.answer(t("invalid_client_id", lang))
        return
    await db.update_profile_field(message.from_user.id, "client_id", cid)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(EditState.phone, F.contact)
async def edit_phone_contact(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    phone = normalize_phone(message.contact.phone_number)
    if not phone:
        await message.answer(t("invalid_phone", lang))
        return
    await db.update_profile_field(message.from_user.id, "phone", phone)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(EditState.phone, F.text)
async def edit_phone_text(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if message.text.strip() in CANCEL_TEXTS:
        return
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(t("invalid_phone", lang))
        return
    await db.update_profile_field(message.from_user.id, "phone", phone)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(EditState.location, F.location)
async def edit_location_pin(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    await db.update_location(
        message.from_user.id, message.location.latitude, message.location.longitude
    )
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(EditState.location, F.text)
async def edit_location_text(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    note = message.text.strip()
    if note in CANCEL_TEXTS:
        return
    await db.update_location(message.from_user.id, None, None, address_note=note)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))


@router.message(EditState.address_note, F.text)
async def edit_note_text(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    raw = message.text.strip()
    if raw in CANCEL_TEXTS:
        return
    note = None if raw in SKIP_TEXTS else raw
    await db.update_profile_field(message.from_user.id, "address_note", note)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(t("profile_saved", lang), reply_markup=main_menu_kb(lang, is_admin))
