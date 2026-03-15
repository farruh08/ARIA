# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Language / i18n
#  Supports: English (en), Uzbek (uz), Russian (ru)
# ═══════════════════════════════════════════════════════════════

STRINGS = {
    # ── Registration ───────────────────────────────────────────
    "welcome_new": {
        "en": "👋 <b>Welcome to ARIA!</b>\n\nI'm your Adaptive Response Intelligence Agent 🤖\n\n📝 <b>Step 1/2</b> — What is your name?\nPlease type your full name:",
        "uz": "👋 <b>ARIA'ga xush kelibsiz!</b>\n\nMen sizning aqlli yordamchingizman 🤖\n\n📝 <b>1/2-qadam</b> — Ismingiz nima?\nTo'liq ismingizni kiriting:",
        "ru": "👋 <b>Добро пожаловать в ARIA!</b>\n\nЯ ваш интеллектуальный помощник 🤖\n\n📝 <b>Шаг 1/2</b> — Как вас зовут?\nВведите ваше полное имя:",
    },
    "name_too_short": {
        "en": "⚠️ Please enter a valid name (min 2 characters).",
        "uz": "⚠️ Iltimos, to'g'ri ism kiriting (kamida 2 ta belgi).",
        "ru": "⚠️ Пожалуйста, введите корректное имя (минимум 2 символа).",
    },
    "ask_phone": {
        "en": "✅ Nice to meet you, <b>{name}</b>!\n\n📱 <b>Step 2/2</b> — Please share your phone number.\n\n👇 Tap the button below. Typing is not accepted.\n<i>(Required for verification)</i>",
        "uz": "✅ Tanishganimdan xursandman, <b>{name}</b>!\n\n📱 <b>2/2-qadam</b> — Telefon raqamingizni ulashing.\n\n👇 Quyidagi tugmani bosing. Yozish qabul qilinmaydi.\n<i>(Tasdiqlash uchun kerak)</i>",
        "ru": "✅ Приятно познакомиться, <b>{name}</b>!\n\n📱 <b>Шаг 2/2</b> — Поделитесь номером телефона.\n\n👇 Нажмите кнопку ниже. Вводить вручную нельзя.\n<i>(Необходимо для верификации)</i>",
    },
    "share_phone_btn": {
        "en": "📱 Share my phone number",
        "uz": "📱 Telefon raqamimni ulashish",
        "ru": "📱 Поделиться номером телефона",
    },
    "wrong_contact": {
        "en": "⚠️ Please share <b>your own</b> number, not someone else's.",
        "uz": "⚠️ Iltimos, <b>o'z</b> raqamingizni ulashing, boshqasini emas.",
        "ru": "⚠️ Пожалуйста, поделитесь <b>своим</b> номером, а не чужим.",
    },
    "type_not_accepted": {
        "en": "⚠️ Please use the <b>button</b> below to share your phone number:",
        "uz": "⚠️ Iltimos, telefon raqamingizni ulashish uchun quyidagi <b>tugmani</b> bosing:",
        "ru": "⚠️ Пожалуйста, используйте <b>кнопку</b> ниже для отправки номера:",
    },
    "reg_complete": {
        "en": "🎉 <b>Registration complete!</b>\n\n👤 {name}\n📱 <code>{phone}</code>\n\nWelcome! 🚀",
        "uz": "🎉 <b>Ro'yxatdan o'tish yakunlandi!</b>\n\n👤 {name}\n📱 <code>{phone}</code>\n\nXush kelibsiz! 🚀",
        "ru": "🎉 <b>Регистрация завершена!</b>\n\n👤 {name}\n📱 <code>{phone}</code>\n\nДобро пожаловать! 🚀",
    },
    "blocked": {
        "en": "⛔ You have been blocked from using this bot.",
        "uz": "⛔ Siz ushbu botdan foydalanish huquqidan mahrum etildingiz.",
        "ru": "⛔ Вы заблокированы в этом боте.",
    },
    "register_first": {
        "en": "👋 Please send /start to register first.",
        "uz": "👋 Iltimos, avval ro'yxatdan o'tish uchun /start yuboring.",
        "ru": "👋 Пожалуйста, отправьте /start для регистрации.",
    },
    # ── Welcome back ───────────────────────────────────────────
    "welcome_back": {
        "en": "👋 <b>Welcome back, {name}!</b>\n\nChoose what to do:",
        "uz": "👋 <b>Xush kelibsiz, {name}!</b>\n\nNima qilmoqchisiz:",
        "ru": "👋 <b>С возвращением, {name}!</b>\n\nЧто хотите сделать:",
    },
    "dashboard_welcome": {
        "en": "🤖 <b>ARIA Dashboard</b>\n\nWhat would you like to do, {name}?",
        "uz": "🤖 <b>ARIA Boshqaruv paneli</b>\n\nNima qilmoqchisiz, {name}?",
        "ru": "🤖 <b>Панель ARIA</b>\n\nЧто хотите сделать, {name}?",
    },
    # ── Language selection ──────────────────────────────────────
    "choose_lang": {
        "en": "🌐 Please choose your language:",
        "uz": "🌐 Iltimos, tilingizni tanlang:",
        "ru": "🌐 Пожалуйста, выберите язык:",
    },
    "lang_saved": {
        "en": "✅ Language set to English!",
        "uz": "✅ Til O'zbekcha qilib sozlandi!",
        "ru": "✅ Язык установлен: Русский!",
    },
    # ── Dashboard buttons ───────────────────────────────────────
    "btn_chat": {
        "en": "Chat", "uz": "Suhbat", "ru": "Чат",
    },
    "btn_find_images": {
        "en": "Find Images", "uz": "Rasm Topish", "ru": "Найти фото",
    },
    "btn_web_search": {
        "en": "Web Search", "uz": "Qidiruv", "ru": "Поиск",
    },
    "btn_my_profile": {
        "en": "My Profile", "uz": "Mening Profilim", "ru": "Мой профиль",
    },
    "btn_help": {
        "en": "Help", "uz": "Yordam", "ru": "Помощь",
    },
    "btn_clear_history": {
        "en": "Clear History", "uz": "Tarixni Tozalash", "ru": "Очистить историю",
    },
    "btn_language": {
        "en": "Language", "uz": "Til", "ru": "Язык",
    },
    # ── Chat responses ──────────────────────────────────────────
    "go_ahead": {
        "en": "💬 Go ahead, I'm listening! 😊",
        "uz": "💬 Marhamat, qulayman! 😊",
        "ru": "💬 Слушаю вас! 😊",
    },
    "images_prompt": {
        "en": "🖼 What images would you like to find?\nSend your search term:",
        "uz": "🖼 Qanday rasmlarni topmoqchisiz?\nQidiruv so'zini yuboring:",
        "ru": "🖼 Какие изображения найти?\nОтправьте поисковый запрос:",
    },
    "search_prompt": {
        "en": "🔍 What would you like to search?\nSend your query:",
        "uz": "🔍 Nima qidirmoqchisiz?\nSo'rovingizni yuboring:",
        "ru": "🔍 Что хотите найти?\nОтправьте запрос:",
    },
    "history_cleared": {
        "en": "🗑 Conversation history cleared!",
        "uz": "🗑 Suhbat tarixi tozalandi!",
        "ru": "🗑 История разговора очищена!",
    },
    "searching_images": {
        "en": "🔍 Searching images for: <b>{query}</b>…",
        "uz": "🔍 Rasmlar qidirilmoqda: <b>{query}</b>…",
        "ru": "🔍 Ищу изображения: <b>{query}</b>…",
    },
    "no_images": {
        "en": "😔 No images found for <b>{query}</b>.",
        "uz": "😔 <b>{query}</b> uchun rasm topilmadi.",
        "ru": "😔 Изображения для <b>{query}</b> не найдены.",
    },
    "images_done": {
        "en": "✅ Done!",
        "uz": "✅ Tayyor!",
        "ru": "✅ Готово!",
    },
    "searching_web": {
        "en": "🔍 Searching the web…",
        "uz": "🔍 Internetda qidirilmoqda…",
        "ru": "🔍 Ищу в интернете…",
    },
    "no_answer": {
        "en": "🤔 Couldn't find an answer. Notified my trainer!",
        "uz": "🤔 Javob topa olmadim. O'qituvchimga xabar berdim!",
        "ru": "🤔 Не удалось найти ответ. Уведомил тренера!",
    },
    "no_video": {
        "en": "📵 I can't play videos — but I can find images or answer questions!",
        "uz": "📵 Video ko'rsata olmayman — lekin rasm topa yoki savollarga javob bera olaman!",
        "ru": "📵 Видео не поддерживается — но могу найти фото или ответить на вопросы!",
    },
    # ── Profile ─────────────────────────────────────────────────
    "profile": {
        "en": "<b>👤 Your Profile</b>\n\n📛 Name: <b>{name}</b>\n🆔 Username: {username}\n📱 Phone: <code>{phone}</code>\n💬 Messages: <b>{msgs}</b>\n📅 Joined: {joined}\n🌐 Language: {lang}",
        "uz": "<b>👤 Sizning profilingiz</b>\n\n📛 Ism: <b>{name}</b>\n🆔 Foydalanuvchi: {username}\n📱 Telefon: <code>{phone}</code>\n💬 Xabarlar: <b>{msgs}</b>\n📅 Qo'shilgan: {joined}\n🌐 Til: {lang}",
        "ru": "<b>👤 Ваш профиль</b>\n\n📛 Имя: <b>{name}</b>\n🆔 Username: {username}\n📱 Телефон: <code>{phone}</code>\n💬 Сообщений: <b>{msgs}</b>\n📅 Регистрация: {joined}\n🌐 Язык: {lang}",
    },
    # ── Help ────────────────────────────────────────────────────
    "help_text": {
        "en": "<b>📖 Help</b>\n\n💬 <b>Chat</b> — talk naturally\n🖼 <b>Find Images</b> — search images\n🔍 <b>Web Search</b> — search the web\nℹ <b>My Profile</b> — your info\n🌐 <b>Language</b> — change language\n🗑 <b>Clear History</b> — reset chat\n🆘 <b>Help</b> — this message\n\nOr just type anything!",
        "uz": "<b>📖 Yordam</b>\n\n💬 <b>Suhbat</b> — erkin gaplashing\n🖼 <b>Rasm Topish</b> — rasm qidiring\n🔍 <b>Qidiruv</b> — internetda qidiring\nℹ <b>Profil</b> — ma'lumotlaringiz\n🌐 <b>Til</b> — tilni o'zgartiring\n🗑 <b>Tarixni Tozalash</b> — suhbatni tozalash\n🆘 <b>Yordam</b> — ushbu xabar\n\nYoki shunchaki yozing!",
        "ru": "<b>📖 Помощь</b>\n\n💬 <b>Чат</b> — общайтесь свободно\n🖼 <b>Найти фото</b> — поиск изображений\n🔍 <b>Поиск</b> — поиск в интернете\nℹ <b>Профиль</b> — ваши данные\n🌐 <b>Язык</b> — сменить язык\n🗑 <b>Очистить историю</b> — сброс чата\n🆘 <b>Помощь</b> — это сообщение\n\nИли просто напишите что-нибудь!",
    },
}

LANG_NAMES = {"en": "🇬🇧 English", "ru": "🇷🇺 Русский"}
DEFAULT_LANG = "en"

# In-memory language store {user_id: "en"/"uz"/"ru"}
_langs: dict[int, str] = {}

def get_lang(user_id: int) -> str:
    return _langs.get(user_id, DEFAULT_LANG)

def set_lang(user_id: int, lang: str):
    if lang in LANG_NAMES:
        _langs[user_id] = lang

def t(key: str, user_id: int, **kwargs) -> str:
    """Translate a string key for a user."""
    lang = get_lang(user_id)
    group = STRINGS.get(key, {})
    text = group.get(lang) or group.get(DEFAULT_LANG) or key
    if kwargs:
        try:
            text = text.format(**kwargs)
        except Exception:
            pass
    return text