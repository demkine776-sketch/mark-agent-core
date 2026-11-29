import os
import sys
import json
import asyncio
import subprocess
import traceback
import urllib.request
import urllib.parse
import re

def send_telegram_msg(text):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if bot_token and chat_id:
        try:
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            payload = json.dumps({"chat_id": chat_id, "text": text[:3500]}).encode('utf-8')
            req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=10) as resp:
                pass
        except Exception as e:
            print(f"Telegram notification error: {e}")

def get_script():
    fallback = "Три бесплатные нейросети 2026 года, которые заменяют целую команду. Первая делает видео по тексту. Вторая пишет код за секунды. Третья озвучивает ролики живым голосом. Сохраняй!"
    try:
        req = urllib.request.Request(
            "https://www.reddit.com/r/artificial/hot.json?limit=5",
            headers={"User-Agent": "MarkAgent/1.0"}
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            children = data.get("data", {}).get("children", [])
            for child in children:
                title = child.get("data", {}).get("title", "")
                if title and not child.get("data", {}).get("stickied", False):
                    clean_title = re.sub(r'[\r\n\t]+', ' ', title).strip()
                    if clean_title:
                        return f"Главный тренд в мире искусственного интеллекта прямо сейчас: {clean_title}. Нейросети развиваются с невероятной скоростью. Подпишись, чтобы быть в курсе!"
    except Exception as e:
        print(f"Reddit error: {e}")
    return fallback

def split_text_chunks(text, max_len=180):
    sentences = re.split(r'([.?!]+)', text)
    chunks = []
    current = ""
    for part in sentences:
        if len(current) + len(part) <= max_len:
            current += part
        else:
            if current.strip():
                chunks.append(current.strip())
            current = part
    if current.strip():
        chunks.append(current.strip())
    return chunks or [text]

def make_voice(script):
    # 1. Попытка edge-tts
    try:
        import edge_tts
        print("Trying edge-tts...")
        async def run_tts():
            communicate = edge_tts.Communicate(script, "ru-RU-DmitryNeural")
            await communicate.save("voice.mp3")
        asyncio.run(run_tts())
        if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 1000:
            print("edge-tts success")
            return
    except Exception as e:
        print(f"edge-tts failed: {e}")

    # 2. Фолбэк Google TTS
    try:
        print("Trying Google TTS fallback...")
        chunks = split_text_chunks(script, 180)
        chunk_files = []
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        for i, chunk in enumerate(chunks):
            if not chunk.strip():
                continue
            enc_q = urllib.parse.quote(chunk.strip())
            tts_url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ru&q={enc_q}"
            req = urllib.request.Request(tts_url, headers=headers)
            chunk_file = f"chunk_{i}.mp3"
            with urllib.request.urlopen(req, timeout=10) as resp, open(chunk_file, "wb") as f:
                f.write(resp.read())
            if os.path.exists(chunk_file) and os.path.getsize(chunk_file) > 0:
                chunk_files.append(chunk_file)

        if chunk_files:
            with open("voice.mp3", "wb") as outfile:
                for cf in chunk_files:
                    with open(cf, "rb") as infile:
                        outfile.write(infile.read())
                    try:
                        os.remove(cf)
                    except Exception:
                        pass
            if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 1000:
                print("Google TTS success")
                return
    except Exception as e:
        print(f"Google TTS failed: {e}")

    # 3. Аварийный фолбэк: генерация тишины
    print("Generating silent audio fallback...")
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono",
        "-t", "15", "-q:a", "9", "-acodec", "libmp3lame", "voice.mp3"
    ], check=True)

def get_audio_duration(file_path):
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", file_path
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        dur = float(res.stdout.strip())
        if dur > 1.0:
            return dur
    except Exception as e:
        print(f"ffprobe error: {e}")
    return 15.0

def make_visuals():
    prompts = [
        "futuristic artificial intelligence neural network glowing abstract 8k",
        "advanced ai robot programming cyber code screens 8k",
        "digital audio wave voice synthesis futuristic hologram 8k",
        "neural network computing brain futuristic technology 8k",
        "cyberpunk neon high tech artificial intelligence future 8k"
    ]
    scene_files = []
    headers = {"User-Agent": "Mozilla/5.0"}
    for i, p in enumerate(prompts):
        fname = f"scene_{i}.jpg"
        img_url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(p)}?width=1080&height=1920&nologo=true"
        try:
            req = urllib.request.Request(img_url, headers=headers)
            with urllib.request.urlopen(req, timeout=12) as resp, open(fname, "wb") as f:
                f.write(resp.read())
            if not os.path.exists(fname) or os.path.getsize(fname) < 1000:
                raise Exception("Empty image")
        except Exception as e:
            print(f"Image {i} download failed ({e}), creating color fallback")
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", "color=c=0x111827:s=1080x1920:d=3",
                "-frames:v", "1", fname
            ], check=True)
        scene_files.append(fname)
    return scene_files

def assemble_video(scenes, voice_path, duration):
    scene_dur = max(2.0, duration / len(scenes))
    with open("concat.txt", "w") as f:
        for sc in scenes:
            f.write(f"file '{sc}'\n")
            f.write(f"duration {scene_dur:.2f}\n")
        f.write(f"file '{scenes[-1]}'\n")

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", "concat.txt",
        "-i", voice_path,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-shortest",
        "out.mp4"
    ]
    subprocess.run(cmd, check=True)

def main():
    try:
        script = get_script()
        print(f"Script: {script}")
        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(script)

        make_voice(script)
        duration = get_audio_duration("voice.mp3")
        print(f"Voice duration: {duration:.2f}s")

        scenes = make_visuals()
        assemble_video(scenes, "voice.mp3", duration)

        if not os.path.exists("out.mp4"):
            raise FileNotFoundError("out.mp4 was not created")
        print("Pipeline finished successfully! out.mp4 ready.")
    except Exception:
        err = traceback.format_exc()
        print(err)
        send_telegram_msg(f"Worker Error:\n{err}")
        with open("run.log", "a", encoding="utf-8") as f:
            f.write("\n" + err)
        sys.exit(1)

if __name__ == "__main__":
    main()
