import os, json, asyncio, subprocess, traceback, urllib.request, urllib.parse
import edge_tts

def send_tg(text):
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if t and c:
        data = json.dumps({"chat_id": c, "text": text[:3500]}).encode("utf-8")
        req = urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data=data, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req)
        except Exception:
            pass

def get_script():
    try:
        req = urllib.request.Request("https://www.reddit.com/r/artificial/hot.json?limit=5", headers={"User-Agent": "MarkAgent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            title = json.loads(r.read().decode())["data"]["children"][0]["data"]["title"]
            return f"Главный тренд ИИ прямо сейчас: {title}. Это меняет правила игры в 2026 году. Подписывайся, чтобы не пропустить главное!"
    except Exception:
        return "Три бесплатные нейросети 2026 года, которые заменяют целую команду. Первая делает видео по тексту. Вторая пишет код за секунды. Третья озвучивает ролики живым голосом. Сохраняй!"

def make_voice(text):
    try:
        asyncio.run(edge_tts.Communicate(text, "ru-RU-DmitryNeural").save("voice.mp3"))
        if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
            return
    except Exception:
        pass
    try:
        chunks = [text[i:i+180] for i in range(0, len(text), 180)]
        with open("voice.mp3", "wb") as out:
            for ch in chunks:
                url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ru&q={urllib.parse.quote(ch)}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    out.write(r.read())
        if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 500:
            return
    except Exception:
        pass
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "12", "-q:a", "9", "-acodec", "libmp3lame", "voice.mp3"], check=True)

def main():
    try:
        script = get_script()
        make_voice(script)
        prompts = [
            "futuristic artificial intelligence brain glowing neon 9:16 vertical",
            "cyberpunk robot working on holographic screen vertical 4k",
            "digital neural network data stream dark blue neon vertical",
            "ai studio video production hologram interface vertical",
            "modern smartphone showing viral video analytics neon vertical"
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
            subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x111827:s=1080x1920:d=3", "-frames:v", "1", fn], check=True)
            imgs.append(fn)

        with open("list.txt", "w") as f:
            for fn in imgs:
                f.write(f"file '{fn}'\nduration 2.5\n")
            f.write(f"file '{imgs[-1]}'\n")

        subprocess.run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt",
            "-i", "voice.mp3", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", "out.mp4"
        ], check=True)

        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(script)
    except Exception:
        send_tg(traceback.format_exc())

if __name__ == "__main__":
    main()
