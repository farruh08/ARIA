# ═══════════════════════════════════════════════════════════════
#  ARIA Bot — Main Entry Point
# ═══════════════════════════════════════════════════════════════
import asyncio, logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import config, database as db, knowledge as kb_mod
import handlers_admin, handlers_register, handlers_chat

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
log = logging.getLogger("ARIA")

async def main():
    db.init_db()
    kb = kb_mod.load_kb()
    log.info(f"KB: {len(kb)} rules")

    handlers_admin.set_kb(kb)
    handlers_chat.set_kb(kb)

    bot = Bot(token=config.BOT_TOKEN,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp  = Dispatcher(storage=MemoryStorage())

    # Router order:
    # 1. admin   — IsAdmin filter, catches /start + all admin messages FIRST
    # 2. register — IsNotAdmin filter, handles new user /start + registration FSM
    # 3. chat    — handles registered user chat + buttons
    dp.include_router(handlers_admin.router)
    dp.include_router(handlers_register.router)
    dp.include_router(handlers_chat.router)

    try:
        await bot.send_message(config.ADMIN_ID,
            f"<b>🟢 ARIA started!</b>\n\n"
            f"📚 KB: {len(kb)} rules\n👥 Users: {db.get_user_count()}\n"
            f"🤖 Anthropic: {'✅' if config.ANTHROPIC_KEY else '❌'}\n"
            f"🔍 Google: {'✅' if config.GOOGLE_API_KEY and config.GOOGLE_CSE_ID else '❌'}")
    except Exception as e:
        log.warning(f"Startup notify failed: {e}")

    log.info("Polling started.")
    await dp.start_polling(bot, allowed_updates=["message","callback_query"])

if __name__ == "__main__":
    asyncio.run(main())