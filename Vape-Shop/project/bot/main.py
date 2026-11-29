import asyncio

from aiogram import Bot, Dispatcher

from db import init_schema
from settings import SETTINGS, get_admin_ids

from handlers import (
    router,
    set_admin_ids,
    set_channel_id,
    set_runtime,
    was_shutdown_requested,
)


async def main() -> None:
    init_schema()

    bot_token = str(SETTINGS.get("bot_token", "")).strip()
    channel_id = int(SETTINGS.get("orders_chat_id", 0))
    admin_ids = get_admin_ids()

    if not bot_token:
        raise ValueError("bot_token is missing in settings.json")
    if not channel_id:
        raise ValueError("orders_chat_id is missing in settings.json")

    set_channel_id(channel_id)
    set_admin_ids(admin_ids)

    bot = Bot(token=bot_token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    set_runtime(dispatcher)

    print("Bot started successfully")
    try:
        await dispatcher.start_polling(bot, close_bot_session=False)
    finally:
        await bot.session.close()
        if was_shutdown_requested():
            print("Bot stopped via admin command")


if __name__ == "__main__":
    asyncio.run(main())
