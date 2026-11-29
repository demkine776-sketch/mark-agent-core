import os
import json
import subprocess
import traceback
import urllib.request
import urllib.parse

def send_tg(text):
    t = os.environ.get("TELEGRAM_BOT_TOKEN")
    c = os.environ.get("TELEGRAM_CHAT_ID")
    if t and c:
        try:
            data = json.dumps({"chat_id": c, "text": text[:3500]}).encode("utf-8")
            req = urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data=data, headers={"Content-Type": "application/json"})
            urllib.request.urlopen(req, timeout=10)
        except Exception:
            pass

def get_script():
    try:
        req = urllib.request.Request("https://www.reddit.com/r/artificial/hot.json?limit=5", headers={"User-Agent": "MarkAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
            title = data["data"]["children"][0]["data"]["title"]
            return f"Главный тренд искусственного интеллекта прямо сейчас: {title}. Это полностью меняет индустрию в 2026 году. Подписывайся, чтобы быть первым!"
    except Exception:
        return "Три бесплатные нейросети 2026 года, которые заменяют целую команду специалистов. Первая делает видео по тексту. Вторая пишет код за секунды. Третья озвучивает ролики живым голосом. Сохраняй, чтобы не потерять!"

def make_voice(text):
    try:
        words = text.split()
        chunks = []
        cur = ""
        for w in words:
            if len(cur) + len(w) + 1 <= 140:
                cur = f"{cur} {w}".strip()
            else:
                if cur:
                    chunks.append(cur)
                cur = w
        if cur:
            chunks.append(cur)

        with open("voice.mp3", "wb") as out:
            for ch in chunks:
                url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ru&q={urllib.parse.quote(ch)}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    out.write(r.read())

        if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
            return
    except Exception:
        pass

    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "15", "-q:a", "9", "-acodec", "libmp3lame", "voice.mp3"], check=True)

def main():
    try:
        script = get_script()
        make_voice(script)

        prompts = [
            "futuristic artificial intelligence glowing neural core vertical 9:16 cinematic",
            "cyberpunk android programmer working with holographic screen vertical",
            "digital neural network glowing data stream vertical high quality",
            "high tech ai media generation studio dark vertical",
            "futuristic smartphone glowing video analytics vertical 4k"
        ]

        imgs = []
        for i, p in enumerate(prompts):
            fn = f"img_{i}.jpg"
            try:
                url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(p)}?width=1080&height=1920&nologo=true"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    data = r.read()
                if len(data) > 1000:
                    with open(fn, "wb") as f:
                        f.write(data)
                    imgs.append(fn)
                    continue
            except Exception:
                pass

            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x0f172a:s=1080x1920:d=3", "-frames:v", "1", fn], check=True)
            imgs.append(fn)

        with open("list.txt", "w") as f:
            for fn in imgs:
                f.write(f"file '{fn}'\nduration 3.0\n")
            f.write(f"file '{imgs[-1]}'\n")

        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "voice.mp3",
            "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,format=yuv420p",
            "-c:v", "libx264", "-c:a", "aac", "-shortest", "out.mp4"
        ], check=True)

        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(script[:120])

    except Exception:
        send_tg(traceback.format_exc())

main()
