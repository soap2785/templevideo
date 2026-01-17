from asyncio import run

from app.app import dp, bot
from app.app.bot import commands


async def Start() -> None:
    dp.include_routers(*commands.__all__)
    await dp.start_polling(bot)

run(Start())
