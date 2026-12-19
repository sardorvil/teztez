from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from texts import HOURLY_SLOTS, t


def lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="O‘zbekcha 🇺🇿", callback_data="lang:uz"),
                InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang:ru"),
            ]
        ]
    )


def main_menu_kb(lang: str, is_admin: bool = False) -> ReplyKeyboardMarkup:
    rows = [
        [
            KeyboardButton(text=t("btn_order", lang)),
            KeyboardButton(text=t("btn_my_orders", lang)),
        ],
        [
            KeyboardButton(text=t("btn_profile", lang)),
            KeyboardButton(text=t("btn_support", lang)),
        ],
        [KeyboardButton(text=t("btn_lang", lang))],
    ]
    if is_admin:
        rows.append([KeyboardButton(text=t("btn_admin", lang))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t("btn_cancel", lang))]],
        resize_keyboard=True,
    )


def phone_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("btn_share_phone", lang), request_contact=True)],
            [KeyboardButton(text=t("btn_cancel", lang))],
        ],
        resize_keyboard=True,
    )


def location_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("btn_share_location", lang), request_location=True)],
            [KeyboardButton(text=t("btn_cancel", lang))],
        ],
        resize_keyboard=True,
    )


def skip_or_cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("btn_skip", lang))],
            [KeyboardButton(text=t("btn_cancel", lang))],
        ],
        resize_keyboard=True,
    )


def profile_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t("btn_edit_id", lang), callback_data="prof:id"),
                InlineKeyboardButton(text=t("btn_edit_phone", lang), callback_data="prof:phone"),
            ],
            [
                InlineKeyboardButton(text=t("btn_edit_location", lang), callback_data="prof:loc"),
                InlineKeyboardButton(text=t("btn_edit_note", lang), callback_data="prof:note"),
            ],
        ]
    )


def _hourly_rows(per_row: int = 2) -> list[list[InlineKeyboardButton]]:
    buttons = [
        InlineKeyboardButton(text=f"🕓 {slot}", callback_data=f"slot:{slot}")
        for slot in HOURLY_SLOTS
    ]
    return [buttons[i : i + per_row] for i in range(0, len(buttons), per_row)]


def time_slot_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            *_hourly_rows(),
            [InlineKeyboardButton(text=t("btn_cancel", lang), callback_data="order:cancel_draft")],
        ]
    )


def payment_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t("pay_cash", lang), callback_data="pay:cash"),
                InlineKeyboardButton(text=t("pay_uzum", lang), callback_data="pay:uzum"),
            ],
            [InlineKeyboardButton(text=t("btn_cancel", lang), callback_data="order:cancel_draft")],
        ]
    )


def my_orders_kb(orders: list[dict], lang: str) -> InlineKeyboardMarkup | None:
    """One cancel button per order that the client can still cancel."""
    rows = [
        [
            InlineKeyboardButton(
                text=t("btn_cancel_my_order", lang, order_id=o["id"]),
                callback_data=f"myord:cancel:{o['id']}",
            )
        ]
        for o in orders
        if o["status"] in ("new", "accepted")
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def cancel_my_order_confirm_kb(order_id: int, lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("btn_cancel_yes", lang), callback_data=f"myord:yes:{order_id}"
                ),
                InlineKeyboardButton(text=t("btn_cancel_no", lang), callback_data="myord:no"),
            ]
        ]
    )


def confirm_order_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("btn_confirm_order", lang), callback_data="order:confirm")],
            [InlineKeyboardButton(text=t("btn_cancel", lang), callback_data="order:cancel_draft")],
        ]
    )


def admin_menu_kb(lang: str, is_super_admin: bool = False) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=t("btn_admin_orders", lang), callback_data="adm:orders:0")],
        [InlineKeyboardButton(text=t("btn_admin_tickets", lang), callback_data="adm:tickets:0")],
        [InlineKeyboardButton(text=t("btn_admin_users", lang), callback_data="adm:users:0")],
    ]
    if is_super_admin:
        rows.append([InlineKeyboardButton(text=t("btn_admin_manage", lang), callback_data="adm:manage")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_manage_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t("btn_add_admin", lang), callback_data="adm:add"),
                InlineKeyboardButton(text=t("btn_remove_admin", lang), callback_data="adm:remove"),
            ],
            [InlineKeyboardButton(text=t("btn_back", lang), callback_data="adm:home")],
        ]
    )


def paginated_list_kb(
    list_prefix: str,
    items: list[tuple[str, str]],
    page: int,
    total_pages: int,
    lang: str = "ru",
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(text=label, callback_data=cb)] for label, cb in items
    ]
    if total_pages > 1:
        nav: list[InlineKeyboardButton] = []
        if page > 0:
            nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"{list_prefix}:{page - 1}"))
        else:
            nav.append(InlineKeyboardButton(text="·", callback_data="adm:noop"))
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="adm:noop"))
        if page + 1 < total_pages:
            nav.append(InlineKeyboardButton(text="➡️", callback_data=f"{list_prefix}:{page + 1}"))
        else:
            nav.append(InlineKeyboardButton(text="·", callback_data="adm:noop"))
        rows.append(nav)
    rows.append([InlineKeyboardButton(text=t("btn_back", lang), callback_data="adm:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_to_list_kb(callback_data: str, lang: str = "ru") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t("btn_back", lang), callback_data=callback_data)]]
    )


def order_action_kb(
    order_id: int,
    status: str,
    lang: str = "ru",
    can_act: bool = True,
    back_cb: str | None = None,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if can_act:
        if status == "new":
            rows.append(
                [
                    InlineKeyboardButton(
                        text=t("btn_order_accept", lang), callback_data=f"ord:{order_id}:accepted"
                    ),
                    InlineKeyboardButton(
                        text=t("btn_order_cancel", lang), callback_data=f"ord:{order_id}:cancelled"
                    ),
                ]
            )
        elif status == "accepted":
            rows.append(
                [
                    InlineKeyboardButton(
                        text=t("btn_order_way", lang), callback_data=f"ord:{order_id}:on_the_way"
                    ),
                    InlineKeyboardButton(
                        text=t("btn_order_edit_time", lang), callback_data=f"ordtime:{order_id}"
                    ),
                    InlineKeyboardButton(
                        text=t("btn_order_cancel", lang), callback_data=f"ord:{order_id}:cancelled"
                    ),
                ]
            )
        elif status == "on_the_way":
            rows.append(
                [
                    InlineKeyboardButton(
                        text=t("btn_order_done", lang), callback_data=f"ord:{order_id}:delivered"
                    ),
                    InlineKeyboardButton(
                        text=t("btn_order_edit_time", lang), callback_data=f"ordtime:{order_id}"
                    ),
                    InlineKeyboardButton(
                        text=t("btn_order_cancel", lang), callback_data=f"ord:{order_id}:cancelled"
                    ),
                ]
            )
    if back_cb:
        rows.append([InlineKeyboardButton(text=t("btn_back", lang), callback_data=back_cb)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def ticket_reply_kb(
    ticket_id: int,
    lang: str = "ru",
    can_reply: bool = True,
    back_cb: str | None = None,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if can_reply:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t("btn_ticket_reply", lang), callback_data=f"tkt:{ticket_id}:reply"
                )
            ]
        )
    if back_cb:
        rows.append([InlineKeyboardButton(text=t("btn_back", lang), callback_data=back_cb)])
    return InlineKeyboardMarkup(inline_keyboard=rows)
