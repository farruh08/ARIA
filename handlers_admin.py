# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Admin Handlers
# ═══════════════════════════════════════════════════════════════
from aiogram import Router, F
from aiogram.filters import Command, BaseFilter
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config, database as db, knowledge as kb_mod, session as sess, keyboards as kb
from keyboards import match_button, BTN_KNOWLEDGE_BASE, BTN_USERS, BTN_API_KEYS
from keyboards import BTN_STATS, BTN_CHAT, BTN_CLEAR_HISTORY

class IsAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        return getattr(event.from_user, "id", None) == config.ADMIN_ID

router = Router()
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

_kb_store: dict = {}
def set_kb(d): global _kb_store; _kb_store = d


class AdminStates(StatesGroup):
    add_trigger   = State()
    add_answer    = State()
    delete_key    = State()
    anth_key      = State()
    google_api    = State()
    google_cse    = State()
    train_correct = State()
    block_id      = State()
    unblock_id    = State()
    broadcast     = State()


# ══════════════════════════════════════════
#  /start  /admin
# ══════════════════════════════════════════
@router.message(Command("start"))
async def admin_start(msg: Message, state: FSMContext):
    await state.clear()
    db.register_user(msg.from_user.id, msg.from_user.username or "",
                     msg.from_user.full_name or "Admin", "admin")
    await msg.answer("<b>🛠 ARIA Admin Dashboard</b>", reply_markup=kb.kb_admin_dashboard())

@router.message(Command("admin"))
async def admin_panel(msg: Message):
    await msg.answer("<b>🛠 ARIA Admin Panel</b>", reply_markup=kb.kb_admin_home())


# ══════════════════════════════════════════
#  FSM HANDLERS — must be registered BEFORE generic F.text handler
# ══════════════════════════════════════════

@router.message(AdminStates.add_trigger)
async def fsm_trigger(msg: Message, state: FSMContext):
    await state.update_data(trigger=msg.text.strip())
    await state.set_state(AdminStates.add_answer)
    await msg.answer(f"Trigger: <code>{msg.text.strip()}</code>\n\nNow send the <b>answer</b>:")

@router.message(AdminStates.add_answer)
async def fsm_answer(msg: Message, state: FSMContext):
    data = await state.get_data()
    kb_mod.add_rule(_kb_store, data["trigger"], msg.text.strip())
    await state.clear()
    await msg.answer(
        f"✅ <b>Rule saved!</b>\n🔑 <code>{kb_mod.normalize(data['trigger'])}</code>\n💬 {msg.text.strip()}",
        reply_markup=kb.kb_admin_dashboard())

@router.message(AdminStates.delete_key)
async def fsm_del(msg: Message, state: FSMContext):
    ok = kb_mod.delete_rule(_kb_store, msg.text.strip())
    await state.clear()
    await msg.answer(
        f"✅ Deleted: <code>{kb_mod.normalize(msg.text.strip())}</code>" if ok else "❌ Not found.",
        reply_markup=kb.kb_admin_dashboard())

@router.message(AdminStates.block_id)
async def fsm_block(msg: Message, state: FSMContext):
    try:
        uid = int(msg.text.strip()); db.block_user(uid); await state.clear()
        await msg.answer(f"🚫 <code>{uid}</code> blocked.", reply_markup=kb.kb_admin_dashboard())
        try: await msg.bot.send_message(uid, "⛔ You have been blocked.")
        except: pass
    except ValueError:
        await msg.answer("❌ Invalid ID. Send a numeric user ID.")

@router.message(AdminStates.unblock_id)
async def fsm_unblock(msg: Message, state: FSMContext):
    try:
        uid = int(msg.text.strip()); db.unblock_user(uid); await state.clear()
        await msg.answer(f"✅ <code>{uid}</code> unblocked.", reply_markup=kb.kb_admin_dashboard())
        try: await msg.bot.send_message(uid, "✅ Unblocked! Send /start.")
        except: pass
    except ValueError:
        await msg.answer("❌ Invalid ID.")

@router.message(AdminStates.broadcast)
async def fsm_broadcast(msg: Message, state: FSMContext):
    """Send broadcast to all non-blocked registered users."""
    text = msg.text.strip()
    await state.clear()
    users = db.get_all_users()
    sent = failed = 0
    progress_msg = await msg.answer(f"📣 Broadcasting to {len(users)} users…")
    for u in users:
        if u["blocked"] or u["user_id"] == config.ADMIN_ID:
            continue
        try:
            await msg.bot.send_message(
                u["user_id"],
                f"📣 <b>Announcement</b>\n\n{text}")
            sent += 1
        except Exception:
            failed += 1
    try:
        await progress_msg.edit_text(
            f"📣 <b>Broadcast complete!</b>\n\n✅ Sent: {sent}\n❌ Failed: {failed}")
    except Exception:
        await msg.answer(f"📣 Done! ✅ {sent} | ❌ {failed}", reply_markup=kb.kb_admin_dashboard())
    await msg.answer("Back to dashboard:", reply_markup=kb.kb_admin_dashboard())

@router.message(AdminStates.anth_key)
async def fsm_anth(msg: Message, state: FSMContext):
    config.ANTHROPIC_KEY = msg.text.strip(); await state.clear()
    try: await msg.delete()
    except: pass
    await msg.answer("✅ Anthropic key saved!", reply_markup=kb.kb_admin_dashboard())

@router.message(AdminStates.google_api)
async def fsm_gapi(msg: Message, state: FSMContext):
    config.GOOGLE_API_KEY = msg.text.strip()
    await state.set_state(AdminStates.google_cse)
    try: await msg.delete()
    except: pass
    await msg.answer("✅ Google API Key saved!\n\nNow send <b>CSE ID</b>:\nprogrammablesearchengine.google.com")

@router.message(AdminStates.google_cse)
async def fsm_gcse(msg: Message, state: FSMContext):
    config.GOOGLE_CSE_ID = msg.text.strip(); await state.clear()
    try: await msg.delete()
    except: pass
    await msg.answer("✅ Google CSE ID saved! Search active.", reply_markup=kb.kb_admin_dashboard())

@router.message(AdminStates.train_correct)
async def fsm_correct(msg: Message, state: FSMContext):
    data = await state.get_data()
    kb_mod.add_rule(_kb_store, data["train_trigger"], msg.text.strip())
    await state.clear()
    await msg.answer(
        f"✅ <b>Corrected!</b>\n🔑 <code>{data['train_trigger']}</code>\n💬 {msg.text.strip()}",
        reply_markup=kb.kb_admin_dashboard())


# ══════════════════════════════════════════
#  GENERIC TEXT — dashboard buttons + teach
#  Registered AFTER FSM handlers
# ══════════════════════════════════════════
@router.message(F.text)
async def admin_text(msg: Message, state: FSMContext):
    btn = match_button(msg.text)

    if btn == BTN_KNOWLEDGE_BASE:
        await msg.answer("<b>📚 Knowledge Base</b>", reply_markup=kb.kb_admin_kb_panel())

    elif btn == BTN_USERS:
        count = db.get_user_count()
        await msg.answer(f"<b>👥 Users</b>\n\nRegistered: <b>{count}</b>",
                         reply_markup=kb.kb_admin_users_panel())

    elif btn == BTN_API_KEYS:
        a = "✅" if config.ANTHROPIC_KEY  else "❌"
        g = "✅" if config.GOOGLE_API_KEY else "❌"
        c = "✅" if config.GOOGLE_CSE_ID  else "❌"
        await msg.answer(f"<b>🔑 API Keys</b>\n\n🤖 Anthropic: {a}\n🔍 Google: {g}\n🆔 CSE: {c}",
                         reply_markup=kb.kb_admin_keys_panel())

    elif btn == BTN_STATS:
        await _send_stats(msg)

    elif btn == BTN_CLEAR_HISTORY:
        sess.clear(msg.from_user.id)
        await msg.answer("🗑 History cleared!", reply_markup=kb.kb_admin_dashboard())

    elif btn == BTN_CHAT:
        await msg.answer("💬 Go ahead, talk to me!", reply_markup=kb.kb_admin_dashboard())

    else:
        # Check pending teach
        pending = sess.get_pending(msg.from_user.id)
        if pending and pending["type"] == "teach":
            answer   = msg.text.strip()
            question = pending["data"]["question"]
            uid      = pending["data"]["user_id"]
            kb_mod.add_rule(_kb_store, question, answer)
            sess.clear_pending(msg.from_user.id)
            await msg.answer(
                f"✅ <b>Taught!</b>\n🔑 <code>{kb_mod.normalize(question)}</code>\n💬 {answer}",
                reply_markup=kb.kb_admin_dashboard())
            try: await msg.bot.send_message(uid, f"✅ Got an answer!\n\n{answer}")
            except: pass
        # else: admin is just chatting — chat handler will process it
        # (admin router has IsAdmin filter, but chat handler also handles admin)


# ══════════════════════════════════════════
#  INLINE CALLBACKS
# ══════════════════════════════════════════
@router.callback_query(F.data == "adm_back_home")
async def cb_back(cq: CallbackQuery):
    await cq.answer()
    await cq.message.edit_text("<b>🛠 ARIA Admin Panel</b>", reply_markup=kb.kb_admin_home())

@router.callback_query(F.data == "adm_kb_panel")
async def cb_kb(cq: CallbackQuery):
    await cq.answer()
    await cq.message.edit_text("<b>📚 Knowledge Base</b>", reply_markup=kb.kb_admin_kb_panel())

@router.callback_query(F.data == "adm_users_panel")
async def cb_users(cq: CallbackQuery):
    await cq.answer()
    count = db.get_user_count()
    await cq.message.edit_text(f"<b>👥 Users</b>\n\nRegistered: <b>{count}</b>",
                               reply_markup=kb.kb_admin_users_panel())

@router.callback_query(F.data == "adm_keys_panel")
async def cb_keys(cq: CallbackQuery):
    await cq.answer()
    a = "✅" if config.ANTHROPIC_KEY  else "❌"
    g = "✅" if config.GOOGLE_API_KEY else "❌"
    c = "✅" if config.GOOGLE_CSE_ID  else "❌"
    await cq.message.edit_text(f"<b>🔑 API Keys</b>\n\n🤖 {a}\n🔍 {g}\n🆔 {c}",
                               reply_markup=kb.kb_admin_keys_panel())

@router.callback_query(F.data.in_({"adm_stats_panel", "adm_refresh_stats"}))
async def cb_stats(cq: CallbackQuery):
    await cq.answer("🔄" if "refresh" in cq.data else "")
    u = db.get_user_count(); m = db.get_total_messages(); r = len(_kb_store)
    await cq.message.edit_text(
        f"<b>📊 Stats</b>\n\n👥 Users: <b>{u}</b>\n💬 Messages: <b>{m}</b>\n📚 Rules: <b>{r}</b>\n\n"
        f"🤖 {'✅' if config.ANTHROPIC_KEY else '❌'}\n"
        f"🔍 {'✅' if config.GOOGLE_API_KEY and config.GOOGLE_CSE_ID else '❌'}",
        reply_markup=kb.kb_admin_stats_panel())

@router.callback_query(F.data == "adm_view_kb")
async def cb_view_kb(cq: CallbackQuery):
    await cq.answer()
    rules = kb_mod.list_rules(_kb_store)
    for chunk in [rules[i:i+3800] for i in range(0, len(rules), 3800)]:
        await cq.message.answer(chunk)

@router.callback_query(F.data == "adm_add_rule")
async def cb_add_rule(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.add_trigger)
    await cq.message.answer("➕ Send the <b>trigger phrase</b>:")

@router.callback_query(F.data == "adm_del_rule")
async def cb_del(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.delete_key)
    await cq.message.answer("🗑 Send the <b>trigger key</b> to delete:")

@router.callback_query(F.data == "adm_list_users")
async def cb_list(cq: CallbackQuery):
    await cq.answer()
    users = db.get_all_users()
    if not users: return await cq.message.answer("No users yet.")
    lines = []
    for u in users[:30]:
        icon = "🚫" if u["blocked"] else "✅"
        un   = f"@{u['username']}" if u["username"] else "—"
        lines.append(f"{icon} <b>{u['full_name']}</b> ({un})\n"
                     f"   ID: <code>{u['user_id']}</code> | {u['phone']} | 💬{u['msg_count']}")
    text = "<b>👥 Users</b>\n\n" + "\n\n".join(lines)
    for chunk in [text[i:i+3800] for i in range(0, len(text), 3800)]:
        await cq.message.answer(chunk)

@router.callback_query(F.data == "adm_block_user")
async def cb_block(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.block_id)
    await cq.message.answer("🚫 Send <b>user ID</b> to block:")

@router.callback_query(F.data == "adm_unblock_user")
async def cb_unblock(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.unblock_id)
    await cq.message.answer("✅ Send <b>user ID</b> to unblock:")

@router.callback_query(F.data == "adm_broadcast")
async def cb_broadcast(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.broadcast)
    count = db.get_user_count()
    await cq.message.answer(
        f"📣 <b>Broadcast</b>\n\nWill send to <b>{count}</b> registered users.\n\nSend your message:")

@router.callback_query(F.data == "adm_set_anth")
async def cb_anth(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.anth_key)
    await cq.message.answer(
        f"🤖 <b>Anthropic Key</b> — {'✅' if config.ANTHROPIC_KEY else '❌'}\n\n"
        "console.anthropic.com → API Keys\n\nSend key (<code>sk-ant-...</code>) — <i>auto-deleted</i>:")

@router.callback_query(F.data == "adm_set_google")
async def cb_google(cq: CallbackQuery, state: FSMContext):
    await cq.answer(); await state.set_state(AdminStates.google_api)
    await cq.message.answer(
        "🔍 <b>Google API Key</b>\nconsole.cloud.google.com → Custom Search API\n\nSend key — <i>auto-deleted</i>:")

@router.callback_query(F.data.startswith("train_approve:"))
async def cb_approve(cq: CallbackQuery):
    await cq.answer("✅"); await cq.message.edit_reply_markup(reply_markup=None)
    await cq.message.answer("✅ <b>Approved</b> — kept in KB.")

@router.callback_query(F.data.startswith("train_discard:"))
async def cb_discard(cq: CallbackQuery):
    trigger = cq.data.split(":",1)[1]; kb_mod.delete_rule(_kb_store, trigger)
    await cq.answer("🗑"); await cq.message.edit_reply_markup(reply_markup=None)
    await cq.message.answer("🗑 <b>Discarded</b> — removed from KB.")

@router.callback_query(F.data.startswith("train_correct:"))
async def cb_correct(cq: CallbackQuery, state: FSMContext):
    trigger = cq.data.split(":",1)[1]; await cq.answer()
    await state.set_state(AdminStates.train_correct)
    await state.update_data(train_trigger=trigger)
    await cq.message.answer(f"✏ Send corrected answer for:\n<code>{trigger}</code>")


# ── Helpers ───────────────────────────────────────────────────
async def notify_admin_unknown(bot, user_id: int, username: str, question: str):
    sess.set_pending(config.ADMIN_ID, "teach", {"user_id": user_id, "question": question})
    await bot.send_message(
        config.ADMIN_ID,
        f"❓ <b>Unknown question</b>\n\n"
        f"👤 @{username or user_id} (<code>{user_id}</code>)\n"
        f"💬 <code>{question}</code>\n\n"
        "<b>Reply with the answer to teach ARIA:</b>")

async def _send_stats(msg: Message):
    u = db.get_user_count(); m = db.get_total_messages(); r = len(_kb_store)
    await msg.answer(
        f"<b>📊 Stats</b>\n\n👥 Users: <b>{u}</b>\n💬 Messages: <b>{m}</b>\n📚 Rules: <b>{r}</b>\n\n"
        f"🤖 Anthropic: {'✅' if config.ANTHROPIC_KEY else '❌'}\n"
        f"🔍 Google: {'✅' if config.GOOGLE_API_KEY and config.GOOGLE_CSE_ID else '❌'}",
        reply_markup=kb.kb_admin_stats_panel())