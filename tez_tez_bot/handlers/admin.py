import html
import logging
import math
from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Config
from db import Database
from handlers.order import format_admin_order_card
from handlers.support import format_admin_ticket_card
from keyboards import (
    admin_manage_kb,
    admin_menu_kb,
    back_to_list_kb,
    cancel_kb,
    main_menu_kb,
    order_action_kb,
    paginated_list_kb,
    ticket_reply_kb,
)
from texts import t, time_slot_label

router = Router()
logger = logging.getLogger(__name__)
CANCEL_TEXTS = {t("btn_cancel", "ru"), t("btn_cancel", "uz")}
PAGE_SIZE = 5
USERS_PAGE_SIZE = 20
ORDERS_PAGE_SIZE = 10


class AdminState(StatesGroup):
    reply_ticket = State()
    set_order_time = State()
    add_admin_id = State()
    remove_admin_id = State()


async def _lang(db: Database, tg_id: int) -> str:
    user = await db.get_user(tg_id)
    return (user.get("lang") if user else None) or "ru"


async def _admin_label(db: Database, admin_id: int | None) -> str | None:
    if not admin_id:
        return None
    adm = await db.get_user(admin_id)
    if not adm:
        return str(admin_id)
    if adm.get("username"):
        return f"@{adm['username']} ({admin_id})"
    if adm.get("first_name"):
        return f"{adm['first_name']} ({admin_id})"
    return str(admin_id)


async def _safe_edit(callback: CallbackQuery, text: str, reply_markup=None) -> None:
    try:
        await callback.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc).lower():
            raise


async def _sync_order_messages(
    bot: Bot, db: Database, config: Config, order: dict, skip_admin_id: int | None = None
) -> None:
    assigned_id = order.get("assigned_admin_id")
    label = await _admin_label(db, assigned_id)
    msgs = await db.get_admin_messages("order", order["id"])
    for m in msgs:
        adm_id = int(m["admin_id"])
        msg_id = int(m["message_id"])
        if skip_admin_id is not None and adm_id == skip_admin_id:
            continue
        adm_lang = await _lang(db, adm_id)
        can_act = (
            order["status"] == "new"
            or assigned_id == adm_id
            or adm_id == config.super_admin_id
        )
        try:
            await bot.edit_message_text(
                chat_id=adm_id,
                message_id=msg_id,
                text=format_admin_order_card(order, adm_lang, admin_label=label),
                reply_markup=order_action_kb(
                    order["id"], order["status"], adm_lang, can_act=can_act
                ),
            )
        except Exception as exc:
            logger.debug("Could not sync order %s msg for admin %s: %s", order["id"], adm_id, exc)


async def _sync_ticket_messages(
    bot: Bot, db: Database, ticket: dict, client: dict | None
) -> None:
    replier_label = await _admin_label(db, ticket.get("replied_by"))
    msgs = await db.get_admin_messages("ticket", ticket["id"])
    for m in msgs:
        adm_id = int(m["admin_id"])
        msg_id = int(m["message_id"])
        adm_lang = await _lang(db, adm_id)
        try:
            await bot.edit_message_text(
                chat_id=adm_id,
                message_id=msg_id,
                text=format_admin_ticket_card(
                    ticket, client, adm_lang, replier_label=replier_label
                ),
                reply_markup=ticket_reply_kb(ticket["id"], adm_lang, can_reply=False),
            )
        except Exception as exc:
            logger.debug("Could not sync ticket %s msg for admin %s: %s", ticket["id"], adm_id, exc)


@router.callback_query(F.data == "adm:noop")
async def noop_cb(callback: CallbackQuery) -> None:
    await callback.answer()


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
    await _safe_edit(callback, t("admin_menu", lang), reply_markup=admin_menu_kb(lang, is_super))
    await callback.answer()


# --- Compact paginated ORDERS list ---
@router.callback_query(F.data == "adm:orders")
@router.callback_query(F.data.startswith("adm:orders:"))
async def list_orders(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        parts = callback.data.split(":")
        page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
        orders, total = await db.list_active_orders_page(page=page, page_size=ORDERS_PAGE_SIZE)
        if total == 0:
            await _safe_edit(
                callback, t("no_active_orders", lang), reply_markup=back_to_list_kb("adm:home", lang)
            )
            await callback.answer()
            return
        total_pages = max(1, math.ceil(total / ORDERS_PAGE_SIZE))
        page = min(page, total_pages - 1)
        items: list[tuple[str, str]] = []
        icon_map = {"new": "🆕", "accepted": "👨‍💼", "on_the_way": "🚚"}
        for o in orders:
            ico = icon_map.get(o["status"], "📦")
            cid = str(o.get("client_id") or "-")[:12]
            slot = time_slot_label(o["time_slot"], lang)
            label = f"{ico} #{o['id']} · {cid} · {slot}"
            items.append((label[:55], f"adm:ord:{o['id']}:{page}"))
        header = (
            f"<b>📦 Faol buyurtmalar ({total})</b> · {page + 1}/{total_pages}"
            if lang == "uz"
            else f"<b>📦 Активные заказы ({total})</b> · {page + 1}/{total_pages}"
        )
        await _safe_edit(
            callback,
            header,
            reply_markup=paginated_list_kb("adm:orders", items, page, total_pages, lang),
        )
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to list orders")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data.startswith("adm:ord:"))
async def view_order_detail(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        _, _, raw_id, raw_page = callback.data.split(":", 3)
        order_id, page = int(raw_id), int(raw_page)
        order = await db.get_order(order_id)
        if not order:
            await callback.answer("Not found", show_alert=True)
            return
        assigned_id = order.get("assigned_admin_id")
        label = await _admin_label(db, assigned_id)
        can_act = (
            order["status"] == "new"
            or assigned_id == callback.from_user.id
            or callback.from_user.id == config.super_admin_id
        )
        await _safe_edit(
            callback,
            format_admin_order_card(order, lang, admin_label=label),
            reply_markup=order_action_kb(
                order_id, order["status"], lang, can_act=can_act, back_cb=f"adm:orders:{page}"
            ),
        )
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to view order detail")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data.startswith("ord:"))
async def on_order_action(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config, bot: Bot
) -> None:
    try:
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
                # Refresh this admin's card so they immediately see who took it
                latest = await db.get_order(order_id)
                latest_label = await _admin_label(db, latest.get("assigned_admin_id"))
                await _safe_edit(
                    callback,
                    format_admin_order_card(latest, lang, admin_label=latest_label),
                    reply_markup=order_action_kb(
                        order_id,
                        latest["status"],
                        lang,
                        can_act=(callback.from_user.id == config.super_admin_id),
                    ),
                )
                await callback.answer(t("order_already_taken", lang), show_alert=True)
                return
        else:
            assigned_id = order.get("assigned_admin_id")
            if (
                order["status"] != "new"
                and assigned_id
                and assigned_id != callback.from_user.id
                and callback.from_user.id != config.super_admin_id
            ):
                await callback.answer(t("order_already_taken", lang), show_alert=True)
                return
            await db.update_order_status(order_id, new_status)

        updated = await db.get_order(order_id)
        assigned_label = await _admin_label(db, updated.get("assigned_admin_id"))
        await _safe_edit(
            callback,
            format_admin_order_card(updated, lang, admin_label=assigned_label),
            reply_markup=order_action_kb(order_id, updated["status"], lang, can_act=True),
        )
        await callback.answer()

        # Sync all other admins' copies of this order card
        await _sync_order_messages(bot, db, config, updated, skip_admin_id=callback.from_user.id)

        if new_status == "accepted":
            # Ask this admin to specify the promised delivery time before notifying with time
            await state.update_data(time_order_id=order_id, is_time_update=False)
            await state.set_state(AdminState.set_order_time)
            await callback.message.answer(
                t("ask_admin_delivery_time", lang, order_id=order_id),
                reply_markup=cancel_kb(lang),
            )
            return

        client = await db.get_user(updated["user_tg_id"])
        client_lang = (client.get("lang") if client else None) or "ru"
        notify_key = f"status_{new_status}"
        try:
            await bot.send_message(updated["user_tg_id"], t(notify_key, client_lang, order_id=order_id))
        except Exception as exc:
            logger.warning("Failed to notify client %s for order %s: %s", updated["user_tg_id"], order_id, exc)
    except Exception as exc:
        logger.exception("Failed to process order action")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data.startswith("ordtime:"))
async def start_edit_order_time(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    lang = await _lang(db, callback.from_user.id)
    if not await db.is_admin(callback.from_user.id, config.super_admin_id):
        await callback.answer(t("admin_denied", lang), show_alert=True)
        return
    order_id = int(callback.data.split(":", 1)[1])
    order = await db.get_order(order_id)
    if not order:
        await callback.answer("Not found", show_alert=True)
        return
    assigned_id = order.get("assigned_admin_id")
    if assigned_id and assigned_id != callback.from_user.id and callback.from_user.id != config.super_admin_id:
        await callback.answer(t("order_already_taken", lang), show_alert=True)
        return
    await state.update_data(time_order_id=order_id, is_time_update=True)
    await state.set_state(AdminState.set_order_time)
    await callback.message.answer(
        t("ask_admin_delivery_time", lang, order_id=order_id),
        reply_markup=cancel_kb(lang),
    )
    await callback.answer()


@router.message(AdminState.set_order_time, F.text)
async def save_admin_order_time(
    message: Message, state: FSMContext, db: Database, config: Config, bot: Bot
) -> None:
    lang = await _lang(db, message.from_user.id)
    if not await db.is_admin(message.from_user.id, config.super_admin_id):
        await state.clear()
        await message.answer(t("admin_denied", lang))
        return
    raw_time = message.text.strip()
    if raw_time in CANCEL_TEXTS:
        return
    if not (1 <= len(raw_time) <= 60):
        await message.answer(t("ask_admin_delivery_time", lang, order_id=""))
        return
    data = await state.get_data()
    order_id = int(data["time_order_id"])
    is_update = bool(data.get("is_time_update"))
    await db.update_order_time(order_id, raw_time)
    await state.clear()

    updated = await db.get_order(order_id)
    if updated:
        await _sync_order_messages(bot, db, config, updated, skip_admin_id=None)
        client = await db.get_user(updated["user_tg_id"])
        client_lang = (client.get("lang") if client else None) or "ru"
        notify_key = "order_time_updated_client" if is_update else "status_accepted_time"
        try:
            await bot.send_message(
                updated["user_tg_id"],
                t(notify_key, client_lang, order_id=order_id, delivery_time=html.escape(raw_time)),
            )
        except Exception as exc:
            logger.warning("Failed to notify client %s about time for order %s: %s", updated["user_tg_id"], order_id, exc)

    await message.answer(
        t("admin_time_saved", lang, order_id=order_id, delivery_time=html.escape(raw_time)),
        reply_markup=main_menu_kb(lang, is_admin=True),
    )


# --- Compact paginated USERS list ---
@router.callback_query(F.data == "adm:users")
@router.callback_query(F.data.startswith("adm:users:"))
async def list_users(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        parts = callback.data.split(":")
        page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
        stats = await db.get_users_stats()
        users, total = await db.list_users_page(page=page, page_size=USERS_PAGE_SIZE)
        if total == 0:
            await _safe_edit(
                callback, t("no_users_yet", lang), reply_markup=back_to_list_kb("adm:home", lang)
            )
            await callback.answer()
            return
        total_pages = max(1, math.ceil(total / USERS_PAGE_SIZE))
        page = min(page, total_pages - 1)
        items: list[tuple[str, str]] = []
        for u in users:
            done = "✅" if (u.get("client_id") and u.get("phone")) else "⬜"
            name_part = f"@{u['username']}" if u.get("username") else (u.get("first_name") or str(u["tg_id"]))
            cid_part = f"{u['client_id']} · " if u.get("client_id") else ""
            label = f"{done} {cid_part}{name_part}"
            items.append((label[:50], f"adm:usr:{u['tg_id']}:{page}"))
        if lang == "uz":
            header = (
                f"<b>👥 Foydalanuvchilar</b> ({page + 1}/{total_pages})\n"
                f"Jami /start: <b>{stats['total']}</b> · Kabinetli: <b>{stats['with_profile']}</b>"
            )
        else:
            header = (
                f"<b>👥 Пользователи</b> ({page + 1}/{total_pages})\n"
                f"Всего /start: <b>{stats['total']}</b> · С кабинетом: <b>{stats['with_profile']}</b>"
            )
        await _safe_edit(
            callback,
            header,
            reply_markup=paginated_list_kb("adm:users", items, page, total_pages, lang),
        )
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to list users")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data.startswith("adm:usr:"))
async def view_user_detail(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        _, _, raw_id, raw_page = callback.data.split(":", 3)
        tg_id, page = int(raw_id), int(raw_page)
        u = await db.get_user(tg_id)
        if not u:
            await callback.answer("Not found", show_alert=True)
            return
        uname = f"@{html.escape(u['username'])}" if u.get("username") else "-"
        fname = html.escape(str(u.get("first_name") or "-"))
        cid = html.escape(str(u.get("client_id") or "-"))
        phone = html.escape(str(u.get("phone") or "-"))
        note = html.escape(str(u.get("address_note") or "-"))
        dt = u["created_at"].strftime("%d.%m.%Y %H:%M") if u.get("created_at") else "-"
        if lang == "uz":
            text = (
                f"<b>👤 Foydalanuvchi</b>\n"
                f"• TG ID: <code>{tg_id}</code>\n"
                f"• Ism: {fname}\n"
                f"• Username: {uname}\n"
                f"• Mijoz ID: <code>{cid}</code>\n"
                f"• Telefon: {phone}\n"
                f"• Mo‘ljal: {note}\n"
                f"• Til: {u.get('lang') or 'ru'}\n"
                f"• Qo‘shilgan: {dt}"
            )
        else:
            text = (
                f"<b>👤 Пользователь</b>\n"
                f"• TG ID: <code>{tg_id}</code>\n"
                f"• Имя: {fname}\n"
                f"• Username: {uname}\n"
                f"• ID клиента: <code>{cid}</code>\n"
                f"• Телефон: {phone}\n"
                f"• Ориентир: {note}\n"
                f"• Язык: {u.get('lang') or 'ru'}\n"
                f"• Дата: {dt}"
            )
        await _safe_edit(callback, text, reply_markup=back_to_list_kb(f"adm:users:{page}", lang))
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to view user detail")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


# --- Compact paginated TICKETS list ---
@router.callback_query(F.data == "adm:tickets")
@router.callback_query(F.data.startswith("adm:tickets:"))
async def list_tickets(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        parts = callback.data.split(":")
        page = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
        tickets, total = await db.list_tickets_page(page=page, page_size=PAGE_SIZE)
        if total == 0:
            await _safe_edit(
                callback, t("no_open_tickets", lang), reply_markup=back_to_list_kb("adm:home", lang)
            )
            await callback.answer()
            return
        total_pages = max(1, math.ceil(total / PAGE_SIZE))
        page = min(page, total_pages - 1)
        items: list[tuple[str, str]] = []
        for tkt in tickets:
            ico = "🟡" if tkt["status"] == "open" else "✅"
            preview = " ".join(str(tkt.get("question_text") or "").split())[:26]
            label = f"{ico} #{tkt['id']} · {preview}"
            items.append((label[:55], f"adm:tkt:{tkt['id']}:{page}"))
        header = (
            f"<b>💬 Mijozlar savollari ({total})</b> · {page + 1}/{total_pages}"
            if lang == "uz"
            else f"<b>💬 Вопросы клиентов ({total})</b> · {page + 1}/{total_pages}"
        )
        await _safe_edit(
            callback,
            header,
            reply_markup=paginated_list_kb("adm:tickets", items, page, total_pages, lang),
        )
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to list tickets")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


@router.callback_query(F.data.startswith("adm:tkt:"))
async def view_ticket_detail(callback: CallbackQuery, db: Database, config: Config) -> None:
    try:
        lang = await _lang(db, callback.from_user.id)
        if not await db.is_admin(callback.from_user.id, config.super_admin_id):
            await callback.answer(t("admin_denied", lang), show_alert=True)
            return
        _, _, raw_id, raw_page = callback.data.split(":", 3)
        ticket_id, page = int(raw_id), int(raw_page)
        tkt = await db.get_ticket(ticket_id)
        if not tkt:
            await callback.answer("Not found", show_alert=True)
            return
        client = await db.get_user(tkt["user_tg_id"])
        replier_label = await _admin_label(db, tkt.get("replied_by"))
        await _safe_edit(
            callback,
            format_admin_ticket_card(tkt, client, lang, replier_label=replier_label),
            reply_markup=ticket_reply_kb(
                ticket_id,
                lang,
                can_reply=(tkt["status"] == "open"),
                back_cb=f"adm:tickets:{page}",
            ),
        )
        await callback.answer()
    except Exception as exc:
        logger.exception("Failed to view ticket detail")
        await callback.answer(f"Ошибка: {str(exc)[:150]}", show_alert=True)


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
            t(
                "ticket_reply_to_user",
                client_lang,
                ticket_id=ticket_id,
                reply_text=html.escape(reply_text),
            ),
        )
    except Exception as exc:
        logger.warning("Failed to send ticket reply to %s: %s", tkt["user_tg_id"], exc)

    # Sync all admins' copies of this ticket so everyone sees who answered it
    updated_tkt = await db.get_ticket(ticket_id)
    await _sync_ticket_messages(bot, db, updated_tkt, client)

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
    await _safe_edit(
        callback,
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
