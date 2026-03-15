# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Keyboards
# ═══════════════════════════════════════════════════════════════
import re
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
)
from lang import t, get_lang, LANG_NAMES

# ── Button keyword constants (language-independent) ───────────
BTN_CHAT          = "Chat"
BTN_FIND_IMAGES   = "Find Images"
BTN_WEB_SEARCH    = "Web Search"
BTN_MY_PROFILE    = "My Profile"
BTN_HELP          = "Help"
BTN_CLEAR_HISTORY = "Clear History"
BTN_LANGUAGE      = "Language"

BTN_KNOWLEDGE_BASE = "Knowledge Base"
BTN_USERS          = "Users"
BTN_API_KEYS       = "API Keys"
BTN_STATS          = "Stats"

# All translated variants of each button (for matching)
_BTN_VARIANTS: dict[str, str] = {}  # filled by _build_variants()

def _build_variants():
    """Build a lookup: any translated text → canonical BTN_* keyword."""
    global _BTN_VARIANTS
    mapping = {
        BTN_CHAT:          "btn_chat",
        BTN_FIND_IMAGES:   "btn_find_images",
        BTN_WEB_SEARCH:    "btn_web_search",
        BTN_MY_PROFILE:    "btn_my_profile",
        BTN_HELP:          "btn_help",
        BTN_CLEAR_HISTORY: "btn_clear_history",
        BTN_LANGUAGE:      "btn_language",
    }
    from lang import STRINGS, LANG_NAMES
    for canonical, key in mapping.items():
        group = STRINGS.get(key, {})
        for lang_val in group.values():
            _BTN_VARIANTS[lang_val.lower()] = canonical
        # also add canonical itself
        _BTN_VARIANTS[canonical.lower()] = canonical
    # admin buttons (English only)
    for b in [BTN_KNOWLEDGE_BASE, BTN_USERS, BTN_API_KEYS, BTN_STATS]:
        _BTN_VARIANTS[b.lower()] = b

_build_variants()

ADMIN_BUTTONS = {BTN_KNOWLEDGE_BASE, BTN_USERS, BTN_API_KEYS, BTN_STATS,
                 BTN_CHAT, BTN_CLEAR_HISTORY}

def strip_emoji(text: str) -> str:
    return re.sub(
        r'^[\U00010000-\U0010ffff\u2000-\u27ff\ufe00-\ufe0f\u200d\u20e3]+\s*',
        '', text).strip()

def match_button(text: str) -> str | None:
    """Return canonical BTN_* keyword or None."""
    if not text:
        return None
    cleaned = strip_emoji(text).lower()
    return _BTN_VARIANTS.get(cleaned)

# ── Registration ──────────────────────────────────────────────
def kb_share_phone(lang: str = "en") -> ReplyKeyboardMarkup:
    from lang import STRINGS
    btn_text = STRINGS["share_phone_btn"].get(lang, "📱 Share my phone number")
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=btn_text, request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True)

def kb_remove() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()

def kb_language_select() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=name, callback_data=f"set_lang:{code}")]
        for code, name in LANG_NAMES.items()
    ])

# ── User dashboard (localised) ────────────────────────────────
def kb_user_dashboard(uid: int = 0) -> ReplyKeyboardMarkup:
    lang = get_lang(uid)
    def btn(key, emoji):
        from lang import STRINGS
        label = STRINGS.get(key, {}).get(lang, key)
        return KeyboardButton(text=f"{emoji} {label}")
    return ReplyKeyboardMarkup(
        keyboard=[
            [btn("btn_chat","💬"),         btn("btn_find_images","🖼")],
            [btn("btn_web_search","🔍"),   btn("btn_my_profile","ℹ")],
            [btn("btn_language","🌐"),     btn("btn_help","🆘")],
            [btn("btn_clear_history","🗑")],
        ],
        resize_keyboard=True)

def kb_user_profile_actions() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🗑 Clear Chat History", callback_data="user_clear_history")],
        [InlineKeyboardButton(text="🌐 Change Language",    callback_data="user_change_lang")],
        [InlineKeyboardButton(text="📊 My Stats",           callback_data="user_stats")],
    ])

# ── Admin dashboard ───────────────────────────────────────────
def kb_admin_dashboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=f"📚 {BTN_KNOWLEDGE_BASE}"),
             KeyboardButton(text=f"👥 {BTN_USERS}")],
            [KeyboardButton(text=f"🔑 {BTN_API_KEYS}"),
             KeyboardButton(text=f"📊 {BTN_STATS}")],
            [KeyboardButton(text=f"💬 {BTN_CHAT}"),
             KeyboardButton(text=f"🗑 {BTN_CLEAR_HISTORY}")],
        ],
        resize_keyboard=True)

def kb_admin_kb_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 View All Rules", callback_data="adm_view_kb")],
        [InlineKeyboardButton(text="➕ Add Rule",        callback_data="adm_add_rule"),
         InlineKeyboardButton(text="🗑 Delete Rule",     callback_data="adm_del_rule")],
        [InlineKeyboardButton(text="◀ Back",             callback_data="adm_back_home")],
    ])

def kb_admin_users_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 List Users",     callback_data="adm_list_users")],
        [InlineKeyboardButton(text="🚫 Block User",     callback_data="adm_block_user"),
         InlineKeyboardButton(text="✅ Unblock User",   callback_data="adm_unblock_user")],
        [InlineKeyboardButton(text="📣 Broadcast",      callback_data="adm_broadcast")],
        [InlineKeyboardButton(text="◀ Back",            callback_data="adm_back_home")],
    ])

def kb_admin_keys_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Anthropic Key",  callback_data="adm_set_anth")],
        [InlineKeyboardButton(text="🔍 Google Keys",    callback_data="adm_set_google")],
        [InlineKeyboardButton(text="◀ Back",            callback_data="adm_back_home")],
    ])

def kb_admin_stats_panel() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Refresh",  callback_data="adm_refresh_stats")],
        [InlineKeyboardButton(text="◀ Back",      callback_data="adm_back_home")],
    ])

def kb_admin_home() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Knowledge Base", callback_data="adm_kb_panel"),
         InlineKeyboardButton(text="👥 Users",          callback_data="adm_users_panel")],
        [InlineKeyboardButton(text="🔑 API Keys",       callback_data="adm_keys_panel"),
         InlineKeyboardButton(text="📊 Stats",          callback_data="adm_stats_panel")],
    ])

def kb_train_review(trigger: str) -> InlineKeyboardMarkup:
    t = trigger[:40]
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Approve", callback_data=f"train_approve:{t}"),
        InlineKeyboardButton(text="✏ Correct",  callback_data=f"train_correct:{t}"),
        InlineKeyboardButton(text="🗑 Discard", callback_data=f"train_discard:{t}"),
    ]])