TEXTS: dict[str, dict[str, str]] = {
    "choose_lang": {
        "ru": "Выберите язык / Tilni tanlang:",
        "uz": "Tilni tanlang / Выберите язык:",
    },
    "lang_saved": {
        "ru": "Язык сохранён: Русский.",
        "uz": "Til saqlandi: O‘zbekcha.",
    },
    "welcome_main": {
        "ru": "Добро пожаловать в бот доставки пункта выдачи <b>Tez Tez (Фергана)</b>!\n\nВыберите действие в меню ниже.",
        "uz": "<b>Tez Tez (Farg‘ona)</b> topshirish punkti yetkazib berish botiga xush kelibsiz!\n\nQuyidagi menyudan kerakli bo‘limni tanlang.",
    },
    "btn_order": {"ru": "🚚 Заказать доставку", "uz": "🚚 Yetkazib berishga buyurtma"},
    "btn_my_orders": {"ru": "📦 Мои заказы", "uz": "📦 Buyurtmalarim"},
    "no_user_orders": {"ru": "У вас пока нет заказов на доставку.", "uz": "Sizda hozircha yetkazib berish buyurtmalari yo‘q."},
    "my_orders_header": {"ru": "<b>Ваши последние заказы:</b>", "uz": "<b>Oxirgi buyurtmalaringiz:</b>"},
    "btn_profile": {"ru": "👤 Мой кабинет", "uz": "👤 Mening kabinetim"},
    "btn_support": {"ru": "💬 Поддержка", "uz": "💬 Yordam"},
    "btn_lang": {"ru": "🌐 Язык", "uz": "🌐 Til"},
    "btn_admin": {"ru": "🛠 Админ-панель", "uz": "🛠 Admin panel"},
    "btn_cancel": {"ru": "❌ Отмена", "uz": "❌ Bekor qilish"},
    "btn_back": {"ru": "⬅️ Назад", "uz": "⬅️ Orqaga"},
    "btn_share_phone": {"ru": "📱 Поделиться контактом", "uz": "📱 Kontaktni ulashish"},
    "btn_share_location": {"ru": "📍 Отправить геолокацию", "uz": "📍 Joylashuvni yuborish"},
    "btn_skip": {"ru": "⏭ Пропустить", "uz": "⏭ O‘tkazib yuborish"},
    "cancelled": {"ru": "Действие отменено.", "uz": "Amal bekor qilindi."},

    # Profile registration & edit
    "need_profile": {
        "ru": "Сначала заполните личный кабинет один раз — потом заказывать доставку можно в пару нажатий.",
        "uz": "Avval shaxsiy kabinetingizni bir marta to‘ldiring — keyin buyurtma berish juda oson bo‘ladi.",
    },
    "ask_client_id": {
        "ru": "Введите ваш <b>ID</b> (например, номер клиента в Tez Tez):",
        "uz": "O‘z <b>ID</b> raqamingizni kiriting (masalan, Tez Tez mijoz raqamingiz):",
    },
    "invalid_client_id": {
        "ru": "ID не должен быть пустым (от 2 до 40 символов). Попробуйте ещё раз:",
        "uz": "ID bo‘sh bo‘lmasligi kerak (2 dan 40 gacha belgi). Qaytadan urinib ko‘ring:",
    },
    "ask_phone": {
        "ru": "Отправьте ваш <b>номер телефона</b> кнопкой ниже или напишите его вручную (например, +998901234567):",
        "uz": "<b>Telefon raqamingizni</b> quyidagi tugma orqali yuboring yoki qo‘lda yozing (masalan, +998901234567):",
    },
    "invalid_phone": {
        "ru": "Не удалось распознать номер. Укажите от 7 до 15 цифр или нажмите «Поделиться контактом»:",
        "uz": "Raqamni aniqlab bo‘lmadi. 7 dan 15 gacha raqam yozing yoki «Kontaktni ulashish» tugmasini bosing:",
    },
    "ask_location": {
        "ru": "Отправьте вашу <b>геолокацию</b> кнопкой ниже или напишите адрес/ориентир текстом:",
        "uz": "<b>Joylashuvingizni (lokatsiya)</b> quyidagi tugma orqali yuboring yoki manzil/mo‘ljalni matn bilan yozing:",
    },
    "ask_address_note": {
        "ru": "Добавьте ориентир или подъезд/квартиру (или нажмите «Пропустить»):",
        "uz": "Mo‘ljal, kirish yoki xonadon raqamini yozing (yoki «O‘tkazib yuborish» ni bosing):",
    },
    "profile_saved": {
        "ru": "✅ Данные сохранены в вашем кабинете!",
        "uz": "✅ Ma’lumotlar kabinetingizda saqlandi!",
    },
    "profile_view": {
        "ru": (
            "<b>Ваш кабинет</b>\n"
            "• ID: <code>{client_id}</code>\n"
            "• Телефон: {phone}\n"
            "• Локация: {location_info}\n"
            "• Ориентир: {address_note}"
        ),
        "uz": (
            "<b>Sizning kabinetingiz</b>\n"
            "• ID: <code>{client_id}</code>\n"
            "• Telefon: {phone}\n"
            "• Lokatsiya: {location_info}\n"
            "• Mo‘ljal: {address_note}"
        ),
    },
    "loc_present": {"ru": "геометка сохранена", "uz": "lokatsiya saqlangan"},
    "loc_absent": {"ru": "не указана", "uz": "ko‘rsatilmagan"},
    "note_absent": {"ru": "не указан", "uz": "ko‘rsatilmagan"},
    "btn_edit_id": {"ru": "✏️ Изменить ID", "uz": "✏️ ID ni o‘zgartirish"},
    "btn_edit_phone": {"ru": "📱 Изменить номер", "uz": "📱 Raqamni o‘zgartirish"},
    "btn_edit_location": {"ru": "📍 Изменить локацию", "uz": "📍 Lokatsiyani o‘zgartirish"},
    "btn_edit_note": {"ru": "📝 Изменить ориентир", "uz": "📝 Mo‘ljalni o‘zgartirish"},

    # Order flow
    "ask_time_slot": {
        "ru": "🚚 Доставка по городу — <b>20 000 сум</b>.\n\nКогда удобно получить доставку?",
        "uz": "🚚 Shahar ichida yetkazib berish — <b>20 000 so‘m</b>.\n\nYetkazib berish qachon qulay?",
    },
    "slot_asap": {"ru": "⚡ Как можно скорее", "uz": "⚡ Imkon qadar tezroq"},
    "slot_morning": {"ru": "🌅 Утром", "uz": "🌅 Ertalab"},
    "slot_evening": {"ru": "🌆 Вечером", "uz": "🌆 Kechqurun"},
    "ask_payment": {
        "ru": "🚚 Доставка по городу — <b>20 000 сум</b>.\n\nКак будете оплачивать доставку?",
        "uz": "🚚 Shahar ichida yetkazib berish — <b>20 000 so‘m</b>.\n\nYetkazib berish uchun qanday to‘laysiz?",
    },
    "slot_pending": {
        "ru": "⏳ Уточняется администратором",
        "uz": "⏳ Admin tomonidan belgilanadi",
    },
    "pay_cash": {"ru": "💵 Наличными", "uz": "💵 Naqd pul"},
    "pay_uzum": {"ru": "💳 Оплата Uzum", "uz": "💳 Uzum orqali to‘lov"},
    "ask_order_comment": {
        "ru": "Напишите комментарий к доставке (например, уточнение адреса или количество посылок) или нажмите «Пропустить»:",
        "uz": "Buyurtmaga izoh yozing (masalan, manzilga aniqlik yoki posilkalar soni) yoki «O‘tkazib yuborish» ni bosing:",
    },
    "confirm_order_text": {
        "ru": (
            "<b>Проверьте заявку на доставку</b>\n"
            "• ID: <code>{client_id}</code>\n"
            "• Телефон: {phone}\n"
            "• Локация: {location_info}\n"
            "• Ориентир: {address_note}\n"
            "• Время: {time_label}\n"
            "• Оплата: {payment_label}\n"
            "• Стоимость доставки: <b>{price}</b>\n"
            "• Комментарий: {comment}"
        ),
        "uz": (
            "<b>Yetkazib berish buyurtmasini tekshiring</b>\n"
            "• ID: <code>{client_id}</code>\n"
            "• Telefon: {phone}\n"
            "• Lokatsiya: {location_info}\n"
            "• Mo‘ljal: {address_note}\n"
            "• Vaqt: {time_label}\n"
            "• To‘lov: {payment_label}\n"
            "• Yetkazib berish narxi: <b>{price}</b>\n"
            "• Izoh: {comment}"
        ),
    },
    "btn_confirm_order": {"ru": "✅ Подтвердить заказ", "uz": "✅ Buyurtmani tasdiqlash"},
    "order_created": {
        "ru": "✅ Заявка <b>#{order_id}</b> принята! Мы уведомим вас, как только курьер её возьмёт.",
        "uz": "✅ <b>#{order_id}</b> raqamli buyurtma qabul qilindi! Kuryer qabul qilishi bilan xabar beramiz.",
    },
    "comment_absent": {"ru": "нет", "uz": "yo‘q"},

    # Status notifications to client
    "status_accepted": {
        "ru": "👨‍💼 Вашу заявку <b>#{order_id}</b> принял администратор/курьер. Скоро сообщим время доставки!",
        "uz": "👨‍💼 <b>#{order_id}</b> buyurtmangiz qabul qilindi. Tez orada yetkazish vaqtini yuboramiz!",
    },
    "status_accepted_time": {
        "ru": "👨‍💼 Вашу заявку <b>#{order_id}</b> принял администратор/курьер.\n🕓 Время доставки: <b>{delivery_time}</b>",
        "uz": "👨‍💼 <b>#{order_id}</b> buyurtmangiz qabul qilindi.\n🕓 Yetkazib berish vaqti: <b>{delivery_time}</b>",
    },
    "order_time_updated_client": {
        "ru": "🕓 Время доставки по заказу <b>#{order_id}</b> обновлено: <b>{delivery_time}</b>",
        "uz": "🕓 <b>#{order_id}</b> buyurtma yetkazib berish vaqti yangilandi: <b>{delivery_time}</b>",
    },
    "ask_admin_delivery_time": {
        "ru": "Напишите время доставки для заказа <b>#{order_id}</b> (например: <i>сегодня в 19:30</i> или <i>через 40 минут</i>):",
        "uz": "<b>#{order_id}</b> buyurtma uchun yetkazish vaqtini yozing (masalan: <i>bugun 19:30 da</i> yoki <i>40 daqiqadan keyin</i>):",
    },
    "admin_time_saved": {
        "ru": "✅ Время доставки для заказа <b>#{order_id}</b> сохранено и отправлено клиенту: <b>{delivery_time}</b>",
        "uz": "✅ <b>#{order_id}</b> buyurtma yetkazish vaqti saqlandi va mijozga yuborildi: <b>{delivery_time}</b>",
    },
    "btn_order_edit_time": {"ru": "🕓 Время", "uz": "🕓 Vaqt"},
    "status_on_the_way": {
        "ru": "🚚 Курьер уже в пути с заказом <b>#{order_id}</b>!",
        "uz": "🚚 Kuryer <b>#{order_id}</b> buyurtmangiz bilan yo‘lda!",
    },
    "status_delivered": {
        "ru": "🎉 Заказ <b>#{order_id}</b> доставлен. Спасибо, что выбрали Tez Tez!",
        "uz": "🎉 <b>#{order_id}</b> buyurtmangiz yetkazildi. Tez Tez ni tanlaganingiz uchun rahmat!",
    },
    "status_cancelled": {
        "ru": "❌ Заявка <b>#{order_id}</b> была отменена. Если есть вопросы — напишите в поддержку.",
        "uz": "❌ <b>#{order_id}</b> buyurtmangiz bekor qilindi. Savollar bo‘lsa, yordam bo‘limiga yozing.",
    },

    # Client-side order cancellation
    "btn_cancel_my_order": {"ru": "❌ Отменить заказ #{order_id}", "uz": "❌ #{order_id} buyurtmani bekor qilish"},
    "confirm_cancel_order": {
        "ru": "Отменить заказ <b>#{order_id}</b>?",
        "uz": "<b>#{order_id}</b> buyurtmani bekor qilasizmi?",
    },
    "btn_cancel_yes": {"ru": "✅ Да, отменить", "uz": "✅ Ha, bekor qilish"},
    "btn_cancel_no": {"ru": "⬅️ Нет, оставить", "uz": "⬅️ Yo‘q, qoldirish"},
    "my_order_cancelled": {
        "ru": "❌ Заказ <b>#{order_id}</b> отменён.",
        "uz": "❌ <b>#{order_id}</b> buyurtma bekor qilindi.",
    },
    "my_order_cannot_cancel": {
        "ru": "Этот заказ уже нельзя отменить — курьер в пути или заказ завершён. Напишите в поддержку.",
        "uz": "Bu buyurtmani endi bekor qilib bo‘lmaydi — kuryer yo‘lda yoki buyurtma yakunlangan. Yordam bo‘limiga yozing.",
    },
    "adm_order_cancelled_by_client": {
        "ru": "❌ Клиент отменил заказ <b>#{order_id}</b> (ID клиента: <code>{client_id}</code>).",
        "uz": "❌ Mijoz <b>#{order_id}</b> buyurtmani bekor qildi (mijoz ID: <code>{client_id}</code>).",
    },

    # Support tickets
    "ask_support_question": {
        "ru": "Напишите ваш вопрос — мы передадим его администраторам Tez Tez, и ответ придёт прямо сюда:",
        "uz": "Savolingizni yozing — biz uni Tez Tez adminlariga yuboramiz va javob shu yerga keladi:",
    },
    "ticket_sent": {
        "ru": "✅ Ваш вопрос <b>#{ticket_id}</b> отправлен администраторам. Ожидайте ответ здесь.",
        "uz": "✅ <b>#{ticket_id}</b> savolingiz adminlarga yuborildi. Javobni shu yerda kuting.",
    },
    "ticket_reply_to_user": {
        "ru": "💬 <b>Ответ поддержки по обращению #{ticket_id}:</b>\n\n{reply_text}",
        "uz": "💬 <b>#{ticket_id} murojaatingizga yordam xizmati javobi:</b>\n\n{reply_text}",
    },

    # Admin panel
    "admin_denied": {"ru": "⛔ Нет доступа.", "uz": "⛔ Ruxsat yo‘q."},
    "admin_menu": {
        "ru": "<b>Админ-панель Tez Tez</b>\nВыберите раздел:",
        "uz": "<b>Tez Tez admin paneli</b>\nBo‘limni tanlang:",
    },
    "btn_admin_orders": {"ru": "📦 Активные заказы", "uz": "📦 Faol buyurtmalar"},
    "btn_admin_tickets": {"ru": "💬 Вопросы клиентов", "uz": "💬 Mijozlar savollari"},
    "btn_admin_users": {"ru": "👥 Пользователи", "uz": "👥 Foydalanuvchilar"},
    "users_stats_header": {
        "ru": "<b>Пользователи бота</b>\n• Всего нажали /start: <b>{total}</b>\n• Заполнили кабинет: <b>{with_profile}</b>\n\n<b>Последние пользователи:</b>",
        "uz": "<b>Bot foydalanuvchilari</b>\n• Jami /start bosganlar: <b>{total}</b>\n• Kabinet to‘ldirganlar: <b>{with_profile}</b>\n\n<b>Oxirgi foydalanuvchilar:</b>",
    },
    "no_users_yet": {"ru": "Пользователей пока нет.", "uz": "Hozircha foydalanuvchilar yo‘q."},
    "btn_admin_manage": {"ru": "👥 Управление админами", "uz": "👥 Adminlarni boshqarish"},
    "btn_order_accept": {"ru": "✅ Принял", "uz": "✅ Qabul qildim"},
    "btn_order_way": {"ru": "🚚 В пути", "uz": "🚚 Yo‘lda"},
    "btn_order_done": {"ru": "🏁 Доставлено", "uz": "🏁 Yetkazildi"},
    "btn_order_cancel": {"ru": "❌ Отменить", "uz": "❌ Bekor qilish"},
    "btn_ticket_reply": {"ru": "↩️ Ответить", "uz": "↩️ Javob berish"},
    "order_already_taken": {
        "ru": "Эта заявка уже принята другим администратором.",
        "uz": "Bu buyurtmani boshqa admin allaqachon qabul qilgan.",
    },
    "no_active_orders": {
        "ru": "Активных заказов сейчас нет.",
        "uz": "Hozircha faol buyurtmalar yo‘q.",
    },
    "no_open_tickets": {
        "ru": "Открытых вопросов сейчас нет.",
        "uz": "Hozircha ochiq savollar yo‘q.",
    },
    "ask_admin_reply": {
        "ru": "Введите ответ на вопрос <b>#{ticket_id}</b>:",
        "uz": "<b>#{ticket_id}</b> savoliga javob yozing:",
    },
    "admin_reply_sent": {
        "ru": "✅ Ответ на обращение <b>#{ticket_id}</b> отправлен клиенту.",
        "uz": "✅ <b>#{ticket_id}</b> murojaatiga javob mijozga yuborildi.",
    },
    "ticket_already_closed": {
        "ru": "На этот вопрос уже ответили.",
        "uz": "Bu savolga allaqachon javob berilgan.",
    },
    "admin_list_header": {
        "ru": "<b>Список админов (Telegram ID):</b>\n{admins}\n\nЧтобы добавить или удалить, нажмите кнопку ниже.",
        "uz": "<b>Adminlar ro‘yxati (Telegram ID):</b>\n{admins}\n\nQo‘shish yoki o‘chirish uchun quyidagi tugmani bosing.",
    },
    "btn_add_admin": {"ru": "➕ Добавить админа", "uz": "➕ Admin qo‘shish"},
    "btn_remove_admin": {"ru": "➖ Удалить админа", "uz": "➖ Adminni o‘chirish"},
    "ask_add_admin_id": {
        "ru": "Отправьте числовой Telegram ID пользователя, которому хотите дать доступ админа:",
        "uz": "Admin huquqini bermoqchi bo‘lgan foydalanuvchining raqamli Telegram ID sini yuboring:",
    },
    "ask_remove_admin_id": {
        "ru": "Отправьте числовой Telegram ID админа, которого хотите удалить:",
        "uz": "O‘chirmoqchi bo‘lgan adminning raqamli Telegram ID sini yuboring:",
    },
    "invalid_tg_id": {
        "ru": "Нужен числовой Telegram ID (только цифры). Попробуйте снова:",
        "uz": "Raqamli Telegram ID kerak (faqat raqamlar). Qaytadan urinib ko‘ring:",
    },
    "admin_added": {"ru": "✅ Пользователь <code>{tg_id}</code> добавлен в админы.", "uz": "✅ Foydalanuvchi <code>{tg_id}</code> adminlarga qo‘shildi."},
    "admin_removed": {"ru": "✅ Пользователь <code>{tg_id}</code> удалён из админов.", "uz": "✅ Foydalanuvchi <code>{tg_id}</code> adminlardan o‘chirildi."},
    "cannot_remove_super": {"ru": "Нельзя удалить главного админа.", "uz": "Asosiy adminni o‘chirib bo‘lmaydi."},
}

TIME_SLOT_KEYS = {
    "asap": "slot_asap",
    "morning": "slot_morning",
    "evening": "slot_evening",  # legacy: kept so old orders still render
}

# Hourly delivery slots offered to the client (stored in DB as "HH:MM").
# Flat delivery price inside the city, in so'm.
DELIVERY_PRICE = 20000

HOURLY_SLOTS = ["18:00", "19:00", "20:00", "21:00"]

PAYMENT_KEYS = {
    "cash": "pay_cash",
    "uzum": "pay_uzum",
}

STATUS_LABELS = {
    "new": {"ru": "Новая", "uz": "Yangi"},
    "accepted": {"ru": "Принята", "uz": "Qabul qilingan"},
    "on_the_way": {"ru": "В пути", "uz": "Yo‘lda"},
    "delivered": {"ru": "Доставлена", "uz": "Yetkazilgan"},
    "cancelled": {"ru": "Отменена", "uz": "Bekor qilingan"},
}


def t(key: str, lang: str = "ru", **kwargs) -> str:
    safe_lang = "uz" if lang == "uz" else "ru"
    template = TEXTS[key][safe_lang]
    return template.format(**kwargs) if kwargs else template


def time_slot_label(slot: str | None, lang: str = "ru") -> str:
    if not slot or slot == "pending":
        return t("slot_pending", lang)
    if slot in TIME_SLOT_KEYS:
        return t(TIME_SLOT_KEYS[slot], lang)
    return f"🕓 {slot}"


def price_label(amount: int | None, lang: str = "ru") -> str:
    amount = DELIVERY_PRICE if amount is None else amount
    return f"{amount:,}".replace(",", " ") + (" so‘m" if lang == "uz" else " сум")


def payment_label(method: str | None, lang: str = "ru") -> str:
    key = PAYMENT_KEYS.get(method or "")
    return t(key, lang) if key else "—"


def status_label(status: str, lang: str = "ru") -> str:
    safe_lang = "uz" if lang == "uz" else "ru"
    return STATUS_LABELS.get(status, {"ru": status, "uz": status})[safe_lang]
