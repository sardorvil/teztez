import html
import logging
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import Config
from db import Database
from handlers.profile import is_profile_complete, start_registration
from keyboards import (
    confirm_order_kb,
    main_menu_kb,
    order_action_kb,
    payment_kb,
    skip_or_cancel_kb,
    time_slot_kb,
)
from texts import (
    DELIVERY_PRICE,
    HOURLY_SLOTS,
    PAYMENT_KEYS,
    payment_label,
    price_label,
    status_label,
    t,
    time_slot_label,
)

router = Router()
logger = logging.getLogger(__name__)

CANCEL_TEXTS = {t("btn_cancel", "ru"), t("btn_cancel", "uz")}
SKIP_TEXTS = {t("btn_skip", "ru"), t("btn_skip", "uz")}


class OrderState(StatesGroup):
    payment = State()
    comment = State()


def format_admin_order_card(
    order: dict, lang: str = "ru", admin_label: str | None = None
) -> str:
    has_gps = order.get("latitude") is not None and order.get("longitude") is not None
    loc_text = (
        f"https://maps.google.com/?q={order['latitude']},{order['longitude']}"
        if has_gps
        else t("loc_absent", lang)
    )
    cid = html.escape(str(order.get("client_id") or "-"))
    phone = html.escape(str(order.get("phone") or "-"))
    note = html.escape(str(order.get("address_note") or t("note_absent", lang)))
    comment = html.escape(str(order.get("comment") or t("comment_absent", lang)))
    assigned = ""
    if order.get("assigned_admin_id"):
        who = html.escape(admin_label or str(order["assigned_admin_id"]))
        lbl = "Qabul qildi" if lang == "uz" else "Принял"
        assigned = f"\n• {lbl}: <b>{who}</b>"
    return (
        f"<b>📦 Заказ #{order['id']}</b> ({status_label(order['status'], lang)})\n"
        f"• ID клиента: <code>{cid}</code>\n"
        f"• Телефон: {phone}\n"
        f"• Локация: {loc_text}\n"
        f"• Ориентир: {note}\n"
        f"• Время: {time_slot_label(order['time_slot'], lang)}\n"
        f"• Оплата: {payment_label(order.get('payment_method'), lang)}\n"
        f"• Доставка: {price_label(order.get('delivery_price'), lang)}\n"
        f"• Комментарий: {comment}{assigned}"
    )


@router.message(F.text.in_({t("btn_my_orders", "ru"), t("btn_my_orders", "uz")}))
async def show_my_orders(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    orders = await db.list_user_orders(message.from_user.id, limit=10)
    if not orders:
        await message.answer(t("no_user_orders", lang))
        return
    lines = [t("my_orders_header", lang), ""]
    for o in orders:
        comment = o.get("comment") or t("comment_absent", lang)
        lines.append(
            f"• <b>#{o['id']}</b> — <b>{status_label(o['status'], lang)}</b> | "
            f"{time_slot_label(o['time_slot'], lang)} ({comment})"
        )
    await message.answer("\n".join(lines))


@router.message(F.text.in_({t("btn_order", "ru"), t("btn_order", "uz")}))
async def start_order(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if not is_profile_complete(user):
        await start_registration(message, state, lang)
        return
    await message.answer(t("ask_time_slot", lang), reply_markup=time_slot_kb(lang))


@router.callback_query(F.data.startswith("slot:"))
async def on_slot_selected(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    slot = callback.data.split(":", 1)[1]
    if slot not in HOURLY_SLOTS:
        await callback.answer()
        return
    user = await db.get_user(callback.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    await state.update_data(time_slot=slot)
    await state.set_state(OrderState.payment)
    await callback.message.edit_text(
        f"{t('ask_time_slot', lang)}\n→ {time_slot_label(slot, lang)}"
    )
    await callback.message.answer(t("ask_payment", lang), reply_markup=payment_kb(lang))
    await callback.answer()


@router.callback_query(OrderState.payment, F.data.startswith("pay:"))
async def on_payment_selected(callback: CallbackQuery, state: FSMContext, db: Database) -> None:
    method = callback.data.split(":", 1)[1]
    if method not in PAYMENT_KEYS:
        await callback.answer()
        return
    user = await db.get_user(callback.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    await state.update_data(payment_method=method)
    await state.set_state(OrderState.comment)
    await callback.message.edit_text(
        f"{t('ask_payment', lang)}\n→ {payment_label(method, lang)}"
    )
    await callback.message.answer(
        t("ask_order_comment", lang), reply_markup=skip_or_cancel_kb(lang)
    )
    await callback.answer()


@router.message(OrderState.comment, F.text)
async def on_order_comment(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    raw = message.text.strip()
    if raw in CANCEL_TEXTS:
        return
    comment = None if raw in SKIP_TEXTS else raw
    data = await state.get_data()
    slot = data.get("time_slot", "asap")
    await state.update_data(comment=comment)

    has_gps = user.get("latitude") is not None and user.get("longitude") is not None
    text = t(
        "confirm_order_text",
        lang,
        client_id=user.get("client_id") or "-",
        phone=user.get("phone") or "-",
        location_info=t("loc_present", lang) if has_gps else t("loc_absent", lang),
        address_note=user.get("address_note") or t("note_absent", lang),
        time_label=time_slot_label(slot, lang),
        payment_label=payment_label(data.get("payment_method"), lang),
        price=price_label(DELIVERY_PRICE, lang),
        comment=comment or t("comment_absent", lang),
    )
    await message.answer(text, reply_markup=confirm_order_kb(lang))


@router.callback_query(F.data == "order:cancel_draft")
async def on_cancel_draft(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    user = await db.get_user(callback.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    is_admin = await db.is_admin(callback.from_user.id, config.super_admin_id)
    await callback.message.edit_text(t("cancelled", lang))
    await callback.message.answer(
        t("welcome_main", lang), reply_markup=main_menu_kb(lang, is_admin)
    )
    await callback.answer()


@router.callback_query(F.data == "order:confirm")
async def on_confirm_order(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config, bot: Bot
) -> None:
    user = await db.get_user(callback.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    if not is_profile_complete(user):
        await callback.answer(t("need_profile", lang), show_alert=True)
        return

    data = await state.get_data()
    slot = data.get("time_slot", "asap")
    comment = data.get("comment")
    order_id = await db.create_order(
        user_tg_id=callback.from_user.id,
        client_id=user["client_id"],
        phone=user["phone"],
        latitude=user.get("latitude"),
        longitude=user.get("longitude"),
        address_note=user.get("address_note"),
        time_slot=slot,
        comment=comment,
        payment_method=data.get("payment_method"),
        delivery_price=DELIVERY_PRICE,
    )
    await state.clear()

    is_admin = await db.is_admin(callback.from_user.id, config.super_admin_id)
    await callback.message.edit_text(t("order_created", lang, order_id=order_id))
    await callback.message.answer(
        t("welcome_main", lang), reply_markup=main_menu_kb(lang, is_admin)
    )
    await callback.answer()

    order = await db.get_order(order_id)
    admin_ids = await db.list_admin_ids(config.super_admin_id)
    for admin_id in admin_ids:
        try:
            admin_user = await db.get_user(admin_id)
            adm_lang = (admin_user.get("lang") if admin_user else None) or "ru"
            sent = await bot.send_message(
                admin_id,
                format_admin_order_card(order, adm_lang),
                reply_markup=order_action_kb(order_id, "new", adm_lang),
            )
            await db.save_admin_message("order", order_id, admin_id, sent.message_id)
            if order.get("latitude") is not None and order.get("longitude") is not None:
                await bot.send_location(
                    admin_id, latitude=order["latitude"], longitude=order["longitude"]
                )
        except Exception as exc:
            logger.warning("Failed to notify admin %s about order %s: %s", admin_id, order_id, exc)
