from uuid import uuid4
from traceback import print_exc, format_exc

from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from aiohttp import ClientSession
from aiofiles import open
from yt_dlp import YoutubeDL

from app.app import bot
from app.app.static import ERROR_PIC_PATH, COOKIES_PATH

router = Router(name=__name__)
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    )
}


@router.message(F.text.contains('http'))
async def handle_link(message: Message) -> Message:
    if 'youtube.com' in message.text:
        marked_for_removal = await message.reply(
            "Video downloading in process..."
        )
        for slice in message.text.split():
            if 'http' in slice:
                url = slice
                if "?si" in url:
                    url = url[:url.find('?si=')]
                break
        ydl_opts_url = {
            'format': 'best[ext=mp4]/best', 'quiet': True, 'simulate': True,
            'user_agent': HEADERS['User-Agent'], 'cookiefile': COOKIES_PATH,
            'js_runtimes': {'node': {}},
            'extractor_args': {
                'youtube': {
                    'player_client': ['mweb'],
                    'skip': ['web_safari', 'ios', 'android']
                },
                'youtubepot-bgutilhttp': {
                    'base_url': ['http://provider:4416']
                }
            }
        }
        with YoutubeDL(ydl_opts_url) as ydl:
            info = ydl.extract_info(url, download=False)
        uuid4_name: str = f'{uuid4()}.mp4'
        try:
            async with ClientSession() as client:
                async with client.get(info['url']) as resp:
                    if resp.status == 200:
                        async with open(uuid4_name, 'wb') as file:
                            async for chunk in (
                                resp.content.iter_chunked(1024 * 1024)
                            ):
                                await file.write(chunk)
                        await message.reply_video(
                            FSInputFile(uuid4_name),
                            caption=(
                                "🤗 Video downloaded successfully.\n\n"
                                f"<b>{info['title']}</b>\n\n"
                                "Thanks for using!"
                            ), parse_mode="HTML"
                        )
                        await marked_for_removal.delete()
                    else:
                        text = (
                            "Error has occurred"
                            f"resp.status: {resp.status}\n"
                            f"url: {url}"
                        )
                        await bot.send_message(1647244236, text)
                        await message.reply_photo(
                            FSInputFile(ERROR_PIC_PATH),
                            caption=(
                                f"{resp.status} Error has occured. "
                                "Dev notificated."
                            )
                        )
        except Exception:
            print_exc()
            text = (
                "Error has occurred\n"
                f"url: {url}\n"
                f"Exception: {format_exc()}"
            )
            await bot.send_message(1647244236, text)
            await message.reply_photo(
                FSInputFile(ERROR_PIC_PATH),
                caption=(
                    "Error has occured. "
                    "Dev notificated."
                )
            )
        return
