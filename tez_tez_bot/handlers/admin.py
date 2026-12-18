import html
import logging
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Config
from db import Database
from handlers.order import format_admin_order_card
from keyboards import (
    admin_manage_kb,
    admin_menu_kb,
    cancel_kb,
    main_menu_kb,
    order_action_kb,
    ticket_reply_kb,
)
from texts import t

router = Router()
logger = logging.getLogger(__name__)
CANCEL_TEXTS = {t("btn_cancel", "ru"), t("btn_cancel", "uz")}


class AdminState(StatesGroup):
    reply_ticket = State()
    add_admin_id = State()
    remove_admin_id = State()


async def _lang(db: Database, tg_id: int) -> str:
    user = await db.get_user(tg_id)
    return (user.get("lang") if user else None) or "ru"


@router.message(F.text.in_({t("btn_admin", "ru"), t("btn_admin", "uz")}))
async def open_admin_panel(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    lang = await _lang(db, message.from_user.id)
    if not await db.is_admin(message.from_user.id, config.super_admin_id):
        await message.answer(t("admin_denied", lang))
        return
    is_super = message.from_user.id == config.super_admin_id
    await message.answer(t("admin_menu", lang), reply_markup=admin_menu_kb(lang, is_super))


@router.callback_query(F.data == "adm:home")
async def admin_home(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    is_super = callback.from_user.id == config.super_admin_id
    await callback.message.edit_text(t("admin_menu", lang), reply_markup=admin_menu_kb(lang, is_super))
    await callback.answer()


@router.callback_query(F.data == "adm:orders")
async def list_orders(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    orders = await db.list_active_orders()
    if not orders:
        await callback.message.answer(t("no_active_orders", lang))
        await callback.answer()
        return
    for order in orders:
        await callback.message.answer(
            format_admin_order_card(order, lang),
            reply_markup=order_action_kb(order["id"], order["status"], lang),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("ord:"))
async def on_order_action(
    callback: CallbackQuery, db: Database, config: Config, bot: Bot
) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return

    _, raw_id, new_status = callback.data.split(":", 2)
    order_id = int(raw_id)
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Not found", show_alert=True)
        return

    if new_status == "accepted":
        claimed = await db.claim_order(order_id, callback.from_user.id)
        if not claimed:
            await callback.answer(t("order_already_taken", lang), show_alert=True)
            return
    else:
        await db.update_order_status(order_id, new_status)

    updated = await db.get_order(order_id)
    await callback.message.edit_text(
        format_admin_order_card(updated, lang),
        reply_markup=order_action_kb(order_id, updated["status"], lang),
    )
    await callback.answer()

    client = await db.get_user(updated["user_tg_id"])
    client_lang = (client.get("lang") if client else None) or "ru"
    notify_key = f"status_{new_status}"
    try:
        await bot.send_message(updated["user_tg_id"], t(notify_key, client_lang, order_id=order_id))
    except Exception as exc:
        logger.warning("Failed to notify client %s for order %s: %s", updated["user_tg_id"], order_id, exc)


@router.callback_query(F.data == "adm:users")
async def list_users(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        stats = await db.get_users_stats()
        users = await db.list_recent_users(limit=20)
        if not users:
            await callback.message.answer(t("no_users_yet", lang))
            await callback.answer()
            return
        lines = [
            t("users_stats_header", lang, total=stats["total"], with_profile=stats["with_profile"]),
            "",
        ]
        for u in users:
            raw_name = f"@{u['username']}" if u.get("username") else (u.get("first_name") or "-")
            uname = html.escape(str(raw_name))
            cid = html.escape(str(u.get("client_id") or "-"))
            phone = html.escape(str(u.get("phone") or "-"))
            dt = u["created_at"].strftime("%d.%m %H:%M") if u.get("created_at") else "-"
            lines.append(
                f"• <code>{u['tg_id']}</code> | {uname} | ID: {cid} | {phone} | {u['lang']} | {dt}"
            )
        text = "\n".join(lines)
        if len(text) > 4000:
            text = text[:3997] + "..."
        await callback.message.answer(text)
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to list users")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data == "adm:tickets")
async def list_tickets(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    tickets = await db.list_open_tickets()
    if not tickets:
        await callback.message.answer(t("no_open_tickets", lang))
        await callback.answer()
        return
    for tkt in tickets:
        client = await db.get_user(tkt["user_tg_id"])
        cid = (client.get("client_id") if client else None) or "-"
        phone = (client.get("phone") if client else None) or "-"
        text = (
            f"<b>💬 Вопрос #{tkt['id']}</b>\n"
            f"• Пользователь: <code>{tkt['user_tg_id']}</code>\n"
            f"• ID клиента: <code>{cid}</code>\n"
            f"• Телефон: {phone}\n\n"
            f"{tkt['question_text']}"
        )
        await callback.message.answer(text, reply_markup=ticket_reply_kb(tkt["id"], lang))
    await callback.answer()


@router.callback_query(F.data.startswith("tkt:"))
async def start_ticket_reply(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    ticket_id = int(callback.data.split(":")[1])
    tkt = await db.get_ticket(ticket_id)
    if not tkt or tkt["status"] != "open":
        await callback.answer(t("ticket_already_closed", lang), show_alert=True)
        return
    await state.update_data(ticket_id=ticket_id)
    await state.set_state(AdminState.reply_ticket)
    await callback.message.answer(
        t("ask_admin_reply", lang, ticket_id=ticket_id), reply_markup=cancel_kb(lang)
    )
    await callback.answer()


@router.message(AdminState.reply_ticket, F.text)
async def send_ticket_reply(
    message: Message, state: FSMContext, db: Database, config: Config, bot: Bot
) -> None:
    lang = await _lang(db, message.from_user.id)
    if not await db.is_admin(message.from_user.id, config.super_admin_id):
        await state.clear()
        await message.answer(t("admin_denied", lang))
        return
    reply_text = message.text.strip()
    if reply_text in CANCEL_TEXTS:
        return
    data = await state.get_data()
    ticket_id = int(data["ticket_id"])
    tkt = await db.get_ticket(ticket_id)
    if not tkt or tkt["status"] != "open":
        await state.clear()
        await message.answer(
            t("ticket_already_closed", lang), reply_markup=main_menu_kb(lang, is_admin=True)
        )
        return
    ok = await db.reply_ticket(ticket_id, message.from_user.id, reply_text)
    await state.clear()
    if not ok:
        await message.answer(
            t("ticket_already_closed", lang), reply_markup=main_menu_kb(lang, is_admin=True)
        )
        return

    client = await db.get_user(tkt["user_tg_id"])
    client_lang = (client.get("lang") if client else None) or "ru"
    try:
        await bot.send_message(
            tkt["user_tg_id"],
            t("ticket_reply_to_user", client_lang, ticket_id=ticket_id, reply_text=reply_text),
        )
    except Exception as exc:
        logger.warning("Failed to send ticket reply to %s: %s", tkt["user_tg_id"], exc)

    await message.answer(
        t("admin_reply_sent", lang, ticket_id=ticket_id),
        reply_markup=main_menu_kb(lang, is_admin=True),
    )


# --- Super-admin only: manage admin list ---
@router.callback_query(F.data == "adm:manage")
async def manage_admins(callback: CallbackQuery, db: Database, config: Config) -> None:
    lang = await _lang(db, callback.from_user.id)
    if callback.from_user.id != config.super_admin_id:
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    ids = await db.list_admin_ids(config.super_admin_id)
    lines = [
        f"• <code>{aid}</code>" + (" (super)" if aid == config.super_admin_id else "")
        for aid in ids
    ]
    await callback.message.edit_text(
        t("admin_list_header", lang, admins="\n".join(lines)),
        reply_markup=admin_manage_kb(lang),
    )
    await callback.answer()


@router.callback_query(F.data == "adm:add")
async def ask_add_admin(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, callback.from_user.id)
    if callback.from_user.id != config.super_admin_id:
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    await state.set_state(AdminState.add_admin_id)
    await callback.message.answer(t("ask_add_admin_id", lang), reply_markup=cancel_kb(lang))
    await callback.answer()


@router.message(AdminState.add_admin_id, F.text)
async def do_add_admin(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, message.from_user.id)
    if message.from_user.id != config.super_admin_id:
        await state.clear()
        return
    raw = message.text.strip()
    if raw in CANCEL_TEXTS:
        return
    if not raw.isdigit():
        await message.answer(t("invalid_tg_id", lang))
        return
    target_id = int(raw)
    await db.set_admin(target_id, True)
    await state.clear()
    await message.answer(
        t("admin_added", lang, tg_id=target_id), reply_markup=main_menu_kb(lang, is_admin=True)
    )


@router.callback_query(F.data == "adm:remove")
async def ask_remove_admin(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, callback.from_user.id)
    if callback.from_user.id != config.super_admin_id:
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    await state.set_state(AdminState.remove_admin_id)
    await callback.message.answer(t("ask_remove_admin_id", lang), reply_markup=cancel_kb(lang))
    await callback.answer()


@router.message(AdminState.remove_admin_id, F.text)
async def do_remove_admin(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, message.from_user.id)
    if message.from_user.id != config.super_admin_id:
        await state.clear()
        return
    raw = message.text.strip()
    if raw in CANCEL_TEXTS:
        return
    if not raw.isdigit():
        await message.answer(t("invalid_tg_id", lang))
        return
    target_id = int(raw)
    if target_id == config.super_admin_id:
        await message.answer(t("cannot_remove_super", lang))
        return
    await db.set_admin(target_id, False)
    await state.clear()
    await message.answer(
        t("admin_removed", lang, tg_id=target_id), reply_markup=main_menu_kb(lang, is_admin=True)
    )
