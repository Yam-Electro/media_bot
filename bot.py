import os
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from yt_downloader import download_youtube_media

TOKEN = os.getenv("BOT_TOKEN")
SAVE_PATH = "/app/downloads"
SERVER_URL = os.getenv("SERVER_URL", "http://localhost:8000")  # URL для скачивания

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Лимит 50MB для загрузки в Telegram
MAX_UPLOAD_SIZE = 50 * 1024 * 1024

user_links = {}

@dp.message(Command("start"))
async def start_command(message: types.Message):
    await message.answer("Привет! Отправь ссылку на YouTube, чтобы скачать аудио или видео.")

@dp.message()
async def handle_message(message: types.Message):
    url = message.text.strip()
    if not url.startswith("http"):
        await message.answer("Отправь корректную ссылку на видео.")
        return

    user_links[message.from_user.id] = url
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎵 Скачать аудио", callback_data="download_audio")],
        [InlineKeyboardButton(text="🎬 Скачать видео", callback_data="download_video")]
    ])
    await message.answer("Выбери формат загрузки:", reply_markup=keyboard)

@dp.callback_query(F.data.in_(["download_audio", "download_video"]))
async def process_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    url = user_links.get(user_id)

    if not url:
        await callback.message.edit_text("Ссылка не найдена, отправь её снова.")
        return

    mode = "audio" if callback.data == "download_audio" else "video"
    await callback.message.edit_text("⏳ Скачиваю, подожди...")

    try:
        filepath = download_youtube_media(url, SAVE_PATH, mode=mode)
        filename = os.path.basename(filepath)
        file_size = os.path.getsize(filepath)

        if file_size <= MAX_UPLOAD_SIZE:
            if mode == "audio":
                await bot.send_document(chat_id=user_id, document=types.FSInputFile(filepath))
            else:
                await bot.send_video(chat_id=user_id, video=types.FSInputFile(filepath))
            os.remove(filepath)
            await callback.message.edit_text("✅ Готово!")
        else:
            file_url = f"{SERVER_URL}/{filename}"
            await callback.message.edit_text(
                f"⚠️ Файл слишком большой для загрузки в Telegram.\n"
                f"🔗 [Скачать файл]({file_url})", parse_mode="Markdown"
            )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
