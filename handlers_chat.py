# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Chat Handler (all users + admin free chat)
# ═══════════════════════════════════════════════════════════════
import asyncio
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config, ai, search as srch, knowledge as kb_mod
import session as sess, database as db, keyboards as kb
from keyboards import match_button, BTN_CHAT, BTN_FIND_IMAGES, BTN_WEB_SEARCH
from keyboards import BTN_MY_PROFILE, BTN_HELP, BTN_CLEAR_HISTORY, BTN_LANGUAGE
from handlers_admin import notify_admin_unknown
from lang import t, set_lang, get_lang, LANG_NAMES

router = Router()
_kb_store: dict = {}
def set_kb(d): global _kb_store; _kb_store = d

def is_admin(uid): return uid == config.ADMIN_ID

class UserStates(StatesGroup):
    image_query  = State()
    search_query = State()

def user_kb(uid): return kb.kb_admin_dashboard() if is_admin(uid) else kb.kb_user_dashboard(uid)

async def gate(msg: Message) -> bool:
    uid = msg.from_user.id
    if is_admin(uid): return True
    if db.is_blocked(uid):
        await msg.answer(t("blocked", uid)); return False
    if not db.is_registered(uid):
        await msg.answer(t("register_first", uid), reply_markup=kb.kb_remove())
        return False
    return True

# ── Language change callback (for registered users) ───────────
@router.callback_query(F.data.startswith("set_lang:"))
async def cb_lang(cq: CallbackQuery):
    lang_code = cq.data.split(":",1)[1]
    uid = cq.from_user.id
    set_lang(uid, lang_code)
    await cq.answer()
    await cq.message.answer(t("lang_saved", uid), reply_markup=kb.kb_user_dashboard(uid))

@router.callback_query(F.data == "user_change_lang")
async def cb_change_lang(cq: CallbackQuery):
    await cq.answer()
    await cq.message.answer(t("choose_lang", cq.from_user.id),
                            reply_markup=kb.kb_language_select())

# ── Profile callbacks ─────────────────────────────────────────
@router.callback_query(F.data == "user_clear_history")
async def cb_clr(cq: CallbackQuery):
    uid = cq.from_user.id
    sess.clear(uid); await cq.answer("🗑")
    await cq.message.answer(t("history_cleared", uid), reply_markup=kb.kb_user_dashboard(uid))

@router.callback_query(F.data == "user_stats")
async def cb_stats(cq: CallbackQuery):
    u = db.get_user(cq.from_user.id)
    if not u: return await cq.answer("Not found.")
    await cq.answer()
    await cq.message.answer(
        f"<b>📊 Stats</b>\n\n💬 Messages: <b>{u['msg_count']}</b>\n📅 Since: {u['joined_at'][:10]}")

# ── /help ─────────────────────────────────────────────────────
@router.message(Command("help"))
async def cmd_help(msg: Message):
    if not await gate(msg): return
    uid = msg.from_user.id
    if is_admin(uid):
        await msg.answer(
            "<b>📖 Admin Help</b>\n\n📚 KB | 👥 Users | 🔑 Keys | 📊 Stats\n"
            "💬 Chat | 🗑 Clear\n\n/admin — inline panel",
            reply_markup=kb.kb_admin_dashboard())
    else:
        await msg.answer(t("help_text", uid), reply_markup=kb.kb_user_dashboard(uid))

# ── FSM handlers — BEFORE generic F.text ─────────────────────
@router.message(UserStates.image_query, F.text)
async def fsm_img(msg: Message, state: FSMContext):
    if not await gate(msg): return
    await state.clear()
    await _images(msg, msg.text.strip())

@router.message(UserStates.search_query, F.text)
async def fsm_search(msg: Message, state: FSMContext):
    if not await gate(msg): return
    q = msg.text.strip(); await state.clear()
    sess.push(msg.from_user.id, "user", q)
    await _web(msg, q)

# ── MAIN TEXT HANDLER ─────────────────────────────────────────
@router.message(F.text & ~F.text.startswith("/"))
async def handle_text(msg: Message, state: FSMContext):
    uid = msg.from_user.id
    if not await gate(msg): return

    btn = match_button(msg.text)

    if btn == BTN_CHAT:
        return await msg.answer(t("go_ahead", uid), reply_markup=user_kb(uid))

    if btn == BTN_FIND_IMAGES:
        await state.set_state(UserStates.image_query)
        return await msg.answer(t("images_prompt", uid))

    if btn == BTN_WEB_SEARCH:
        await state.set_state(UserStates.search_query)
        return await msg.answer(t("search_prompt", uid))

    if btn == BTN_MY_PROFILE:
        u = db.get_user(uid)
        if not u: return await msg.answer(t("register_first", uid))
        un = f"@{u['username']}" if u["username"] else "—"
        lang_name = LANG_NAMES.get(get_lang(uid), "English")
        return await msg.answer(
            t("profile", uid, name=u["full_name"], username=un,
              phone=u["phone"], msgs=u["msg_count"],
              joined=u["joined_at"][:10], lang=lang_name),
            reply_markup=kb.kb_user_profile_actions())

    if btn == BTN_LANGUAGE:
        return await msg.answer(t("choose_lang", uid), reply_markup=kb.kb_language_select())

    if btn == BTN_HELP:
        return await cmd_help(msg)

    if btn == BTN_CLEAR_HISTORY:
        sess.clear(uid)
        return await msg.answer(t("history_cleared", uid), reply_markup=user_kb(uid))

    # ── Free chat ─────────────────────────────────────────────
    user_text = msg.text.strip()
    db.touch_user(uid)
    sess.push(uid, "user", user_text)
    history = sess.get_history(uid)
    await msg.bot.send_chat_action(msg.chat.id, "typing")

    if config.ANTHROPIC_KEY:
        try: intent_data = await asyncio.to_thread(ai.analyze_intent, user_text, history[:-1])
        except: intent_data = _simple_intent(user_text)
    else:
        intent_data = _simple_intent(user_text)

    intent = intent_data.get("intent", "web_search")
    query  = intent_data.get("query",  user_text)
    direct = intent_data.get("reply",  "")

    if intent == "conversational":
        if direct: reply = direct
        elif config.ANTHROPIC_KEY:
            try: reply = await asyncio.to_thread(ai.conversational_reply, user_text, history[:-1])
            except: reply = "😊"
        else: reply = "😊"
        sess.push(uid, "assistant", reply)
        return await msg.answer(reply, reply_markup=user_kb(uid))

    if intent == "video_request":
        reply = t("no_video", uid)
        sess.push(uid, "assistant", reply)
        return await msg.answer(reply, reply_markup=user_kb(uid))

    if intent == "image_search":
        return await _images(msg, query)

    return await _web(msg, user_text, query)


# ══════════════════════════════════════════
#  IMAGE SEARCH
# ══════════════════════════════════════════
async def _images(msg: Message, query: str):
    uid = msg.from_user.id
    await msg.bot.send_chat_action(msg.chat.id, "upload_photo")
    await msg.answer(t("searching_images", uid, query=query))
    try: images, engine = await asyncio.to_thread(srch.search_images, query)
    except: images, engine = [], "none"
    if not images:
        sess.push(uid, "assistant", f"[No images: {query}]")
        return await msg.answer(t("no_images", uid, query=query), reply_markup=user_kb(uid))
    sess.push(uid, "assistant", f"[Images: {query}]")
    sent = 0
    for img in images[:4]:
        url = img.get("url",""); title = img.get("title","")[:80]
        if not url: continue
        try:
            raw = await asyncio.to_thread(srch.fetch_image_bytes, url)
            await msg.answer_photo(BufferedInputFile(raw, "img.jpg"),
                                   caption=f"🖼 {title}\n<i>via {engine}</i>")
            sent += 1; await asyncio.sleep(0.4)
        except: pass
    await msg.answer(t("images_done", uid) if sent else t("no_images", uid, query=query),
                     reply_markup=user_kb(uid))


# ══════════════════════════════════════════
#  WEB SEARCH
# ══════════════════════════════════════════
async def _web(msg: Message, original: str, query: str = None):
    uid = msg.from_user.id; query = query or original
    mk, ratio = kb_mod.find_best_match(original, _kb_store)
    if mk and ratio >= 0.85:
        raw = _kb_store[mk]
        if ratio >= 0.99 or not config.ANTHROPIC_KEY: reply = raw
        else:
            try: reply = await asyncio.to_thread(ai.polish, raw, original)
            except: reply = raw
        sess.push(uid, "assistant", reply)
        return await msg.answer(reply, reply_markup=user_kb(uid))

    await msg.answer(t("searching_web", uid))
    await msg.bot.send_chat_action(msg.chat.id, "typing")
    try: results, engine = await asyncio.to_thread(srch.search_web, query)
    except: results, engine = [], "none"

    if not results:
        await notify_admin_unknown(msg.bot, uid, msg.from_user.username or str(uid), original)
        reply = t("no_answer", uid)
        sess.push(uid, "assistant", reply)
        return await msg.answer(reply, reply_markup=user_kb(uid))

    try: page = await asyncio.to_thread(srch.scrape_page, results[0]["link"])
    except: page = ""

    if config.ANTHROPIC_KEY:
        try: answer = await asyncio.to_thread(
            ai.synthesize_search, original, results, page, sess.get_history(uid)[:-1])
        except: answer = results[0]["snippet"]
    else:
        answer = results[0]["snippet"]

    sess.push(uid, "assistant", answer)
    await msg.answer(f"{answer}\n\n🔗 <i>via {engine}</i>\n{results[0]['link']}",
                     disable_web_page_preview=True, reply_markup=user_kb(uid))

    if config.ANTHROPIC_KEY:
        try:
            kba = await asyncio.to_thread(ai.generate_kb_entry, original, results)
            kb_mod.add_rule(_kb_store, original, kba)
            await _autotrain(msg.bot, original, kba, kb_mod.normalize(original))
        except: pass

async def _autotrain(bot: Bot, q: str, a: str, trigger: str):
    try:
        await bot.send_message(config.ADMIN_ID,
            f"🤖 <b>Auto-learned</b>\n\n❓ <code>{q[:200]}</code>\n\n💬 {a[:400]}",
            reply_markup=kb.kb_train_review(trigger))
    except: pass

def _simple_intent(text: str) -> dict:
    import re; t2 = text.lower().strip()
    if any(w in t2 for w in ["video","watch","youtube","clip","footage"]):
        return {"intent":"video_request","query":"","reply":""}
    if re.match(r"^(oh|wow|nice|cool|great|awesome|thanks|thank you|lol|haha|so cute|thats|yep|yes|no|okay|ok|sure|hmm|really|cute|sweet|amazing|rahmat|raxmat|yaxshi|spasibo|horosho)",t2):
        return {"intent":"conversational","query":"","reply":"😊"}
    for p in ["image of","images of","picture of","pictures of","photo of","photos of",
              "show me image","find image","rasm","foto","фото","картинка"]:
        if p in t2:
            return {"intent":"image_search","query":t2.replace(p,"").strip() or text,"reply":""}
    return {"intent":"web_search","query":text,"reply":""}