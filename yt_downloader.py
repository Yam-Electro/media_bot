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
        }
    else:  # video
        ydl_opts = {
            'format': 'bestvideo*+bestaudio/best',  # гарантируем лучшее видео
            'merge_output_format': 'mp4',
            'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
            'noplaylist': True,
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(url, download=True)
            filepath = ydl.prepare_filename(result)

            # Если видео, то файл точно должен быть mp4
            if mode == "video":
                base, _ = os.path.splitext(filepath)
                filepath = f"{base}.mp4"

            return filepath
    except Exception as e:
        raise Exception(f"Ошибка при загрузке: {e}")
