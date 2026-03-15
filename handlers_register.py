# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Registration (non-admin users)
# ═══════════════════════════════════════════════════════════════
from aiogram import Router, F
from aiogram.filters import Command, BaseFilter
from aiogram.types import Message, Contact
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import config, database as db, keyboards as kb
from lang import t, set_lang, get_lang, LANG_NAMES

class IsNotAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        return getattr(event.from_user, "id", None) != config.ADMIN_ID

router = Router()
router.message.filter(IsNotAdmin())

class RegStates(StatesGroup):
    name  = State()
    phone = State()

@router.message(Command("start"))
async def start(msg: Message, state: FSMContext):
    await state.clear()
    uid  = msg.from_user.id
    lang = get_lang(uid)
    if db.is_blocked(uid):
        return await msg.answer(t("blocked", uid))
    if db.is_registered(uid):
        user = db.get_user(uid)
        name = user["full_name"] if user else msg.from_user.first_name
        return await msg.answer(
            t("welcome_back", uid, name=name),
            reply_markup=kb.kb_user_dashboard(uid))
    # New user — ask language first
    await msg.answer(t("choose_lang", uid), reply_markup=kb.kb_language_select())
    await state.set_state(RegStates.name)

# Language selection during registration
@router.callback_query(F.data.startswith("set_lang:"))
async def cb_set_lang(cq, state: FSMContext):
    lang_code = cq.data.split(":",1)[1]
    uid = cq.from_user.id
    set_lang(uid, lang_code)
    await cq.answer(t("lang_saved", uid))
    # Now ask for name
    current = await state.get_state()
    if current == RegStates.name or not db.is_registered(uid):
        await cq.message.answer(t("welcome_new", uid), reply_markup=kb.kb_remove())
    else:
        # Already registered, just changed language
        await cq.message.answer(
            t("lang_saved", uid),
            reply_markup=kb.kb_user_dashboard(uid))

@router.message(RegStates.name, F.text)
async def reg_name(msg: Message, state: FSMContext):
    uid  = msg.from_user.id
    name = msg.text.strip()
    if len(name) < 2:
        return await msg.answer(t("name_too_short", uid))
    await state.update_data(full_name=name)
    await state.set_state(RegStates.phone)
    await msg.answer(t("ask_phone", uid, name=name),
                     reply_markup=kb.kb_share_phone(get_lang(uid)))

@router.message(RegStates.phone, F.contact)
async def reg_phone(msg: Message, state: FSMContext):
    uid = msg.from_user.id
    c: Contact = msg.contact
    if c.user_id != uid:
        return await msg.answer(t("wrong_contact", uid),
                                reply_markup=kb.kb_share_phone(get_lang(uid)))
    data = await state.get_data()
    name = data.get("full_name", msg.from_user.full_name or "User")
    db.register_user(uid, msg.from_user.username or "", name, c.phone_number)
    await state.clear()
    await msg.answer(t("reg_complete", uid, name=name, phone=c.phone_number),
                     reply_markup=kb.kb_remove())
    await msg.answer(t("dashboard_welcome", uid, name=name),
                     reply_markup=kb.kb_user_dashboard(uid))

@router.message(RegStates.phone, F.text)
async def reg_phone_text(msg: Message):
    uid = msg.from_user.id
    await msg.answer(t("type_not_accepted", uid),
                     reply_markup=kb.kb_share_phone(get_lang(uid)))