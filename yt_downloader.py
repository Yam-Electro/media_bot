import yt_dlp
import os

def download_youtube_media(url, output_path='.', mode='audio'):
    """
    Скачивает с YouTube аудио (mp3) или видео (mp4) в лучшем качестве.
    mode: 'audio' или 'video'
    """
    if mode == 'audio':
        ydl_opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '320',
            }],
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'noplaylist': True,
            'socket_timeout': 60,
            'retries': 10,
            'extractor_retries': 10,
        }
    else:  # video
        ydl_opts = {
            'format': 'bestvideo*+bestaudio/best',
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'noplaylist': True,
            'socket_timeout': 60,
            'retries': 10,
            'extractor_retries': 10,
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(url, download=True)
            filepath = ydl.prepare_filename(result)

            # Проверяем, существует ли файл с разными расширениями
            base, _ = os.path.splitext(filepath)
            for ext in ['.mp4', '.mkv', '.webm', '.mp3']:
                candidate = f"{base}{ext}"
                if os.path.exists(candidate):
                    return candidate

            # Если ничего не нашли, вернем как есть
            return filepath

    except yt_dlp.utils.DownloadError as e:
        raise Exception(f"Ошибка при загрузке видео: {e}")
    except Exception as e:
        raise Exception(f"Общая ошибка: {e}")
