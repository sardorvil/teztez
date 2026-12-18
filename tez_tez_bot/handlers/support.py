import html
import logging
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from config import Config
from db import Database
from keyboards import cancel_kb, main_menu_kb, ticket_reply_kb
from texts import t

router = Router()
logger = logging.getLogger(__name__)
CANCEL_TEXTS = {t("btn_cancel", "ru"), t("btn_cancel", "uz")}


class SupportState(StatesGroup):
    question = State()


def format_admin_ticket_card(
    ticket: dict,
    client: dict | None,
    lang: str = "ru",
    replier_label: str | None = None,
) -> str:
    client_id_label = html.escape(str((client.get("client_id") if client else None) or "-"))
    phone_label = html.escape(str((client.get("phone") if client else None) or "-"))
    question = html.escape(str(ticket.get("question_text") or ""))
    is_answered = ticket.get("status") == "answered"

    if lang == "uz":
        status_text = "✅ Javob berilgan" if is_answered else "🟡 Ochiq"
        header = f"<b>💬 Savol #{ticket['id']}</b> ({status_text})"
        body = (
            f"• Foydalanuvchi: <code>{ticket['user_tg_id']}</code>\n"
            f"• Mijoz ID: <code>{client_id_label}</code>\n"
            f"• Telefon: {phone_label}\n\n"
            f"{question}"
        )
        if is_answered:
            who = html.escape(replier_label or str(ticket.get("replied_by") or "-"))
            reply_txt = html.escape(str(ticket.get("reply_text") or ""))
            body += f"\n\n✅ <b>Javob berdi:</b> {who}\n<b>Javob:</b> {reply_txt}"
    else:
        status_text = "✅ Отвечен" if is_answered else "🟡 Открыт"
        header = f"<b>💬 Вопрос #{ticket['id']}</b> ({status_text})"
        body = (
            f"• Пользователь: <code>{ticket['user_tg_id']}</code>\n"
            f"• ID клиента: <code>{client_id_label}</code>\n"
            f"• Телефон: {phone_label}\n\n"
            f"{question}"
        )
        if is_answered:
            who = html.escape(replier_label or str(ticket.get("replied_by") or "-"))
            reply_txt = html.escape(str(ticket.get("reply_text") or ""))
            body += f"\n\n✅ <b>Ответил:</b> {who}\n<b>Ответ:</b> {reply_txt}"
    return f"{header}\n{body}"


@router.message(F.text.in_({t("btn_support", "ru"), t("btn_support", "uz")}))
async def start_support(message: Message, state: FSMContext, db: Database) -> None:
    await state.set_state(SupportState.question)
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    await message.answer(t("ask_support_question", lang), reply_markup=cancel_kb(lang))


@router.message(SupportState.question, F.text)
async def submit_question(
    message: Message, state: FSMContext, db: Database, config: Config, bot: Bot
) -> None:
    user = await db.get_user(message.from_user.id)
    lang = (user.get("lang") if user else None) or "ru"
    question = message.text.strip()
    if question in CANCEL_TEXTS:
        return
    ticket_id = await db.create_ticket(message.from_user.id, question)
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id, config.super_admin_id)
    await message.answer(
        t("ticket_sent", lang, ticket_id=ticket_id),
        reply_markup=main_menu_kb(lang, is_admin),
    )

    ticket = await db.get_ticket(ticket_id)
    admin_ids = await db.list_admin_ids(config.super_admin_id)
    for admin_id in admin_ids:
        try:
            admin_user = await db.get_user(admin_id)
            adm_lang = (admin_user.get("lang") if admin_user else None) or "ru"
            sent = await bot.send_message(
                admin_id,
                format_admin_ticket_card(ticket, user, adm_lang),
                reply_markup=ticket_reply_kb(ticket_id, adm_lang),
            )
            await db.save_admin_message("ticket", ticket_id, admin_id, sent.message_id)
        except Exception as exc:
            logger.warning("Failed to notify admin %s about ticket %s: %s", admin_id, ticket_id, exc)
