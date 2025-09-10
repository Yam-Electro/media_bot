import os
import asyncio
import uuid
from fastapi import FastAPI
from fastapi.responses import FileResponse
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from yt_downloader import download_youtube_media

TOKEN = os.getenv("BOT_TOKEN")
SAVE_PATH = "/app/downloads"
SERVER_HOST = "0.0.0.0"
SERVER_PORT = int(os.getenv("HTTP_PORT", 8844))
SERVER_DOMAIN = os.getenv("DOMAIN_NAME", "localhost")

bot = Bot(token=TOKEN)
dp = Dispatcher()
app = FastAPI()

# Лимит Telegram — 50 MB
MAX_UPLOAD_SIZE = 50 * 1024 * 1024

# Маппинг ID -> путь к файлу
file_map = {}
user_links = {}

# ----------------- FastAPI сервер -----------------
@app.get("/f/{file_id}")
async def download_file(file_id: str):
    if file_id not in file_map:
        return {"error": "File not found"}
    return FileResponse(file_map[file_id], filename=os.path.basename(file_map[file_id]))

# ----------------- Telegram бот -----------------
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
            # Генерируем короткий UUID для ссылки
            file_id = str(uuid.uuid4())
            file_map[file_id] = filepath
            file_url = f"http://{SERVER_DOMAIN}:{SERVER_PORT}/f/{file_id}"

            await callback.message.edit_text(
                f"⚠️ Файл слишком большой для загрузки в Telegram.\n"
                f"🔗 Скачать файл: {file_url}"
            )

    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка: {e}")

# ----------------- Запуск одновременно бота и сервера -----------------
async def start_bot():
    await dp.start_polling(bot)

async def start_server():
    import uvicorn
    config = uvicorn.Config(app, host=SERVER_HOST, port=SERVER_PORT, log_level="info")
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    async def main():
        # Запускаем оба сервиса параллельно
        bot_task = asyncio.create_task(start_bot())
        server_task = asyncio.create_task(start_server())
        await asyncio.gather(bot_task, server_task)

    asyncio.run(main())

