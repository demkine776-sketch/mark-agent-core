import os, sys, json, asyncio, subprocess, traceback, urllib.request, urllib.parse
import edge_tts

def send_telegram_msg(text):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if bot_token and chat_id:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text[:3500]}).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        urllib.request.urlopen(req)

async def get_script():
    try:
        req = urllib.request.Request("https://www.reddit.com/r/artificial/hot.json?limit=5", headers={'User-Agent': 'MarkAgent/1.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            title = data['data']['children'][0]['data']['title']
            return f"Трендовая тема: {title}. Это меняет правила игры в 2026 году. Узнай подробности прямо сейчас!"
    except:
        return "Три бесплатные нейросети 2026 года, которые заменяют целую команду. Первая делает видео по тексту. Вторая пишет код за секунды. Третья озвучивает ролики живым голосом. Сохраняй!"

async def main():
    try:
        script = await get_script()
        with open("status.txt", "w") as f: f.write(script)
        
        # Озвучка
        await edge_tts.Communicate(script, "ru-RU-DmitryNeural").save("voice.mp3")
        
        # Скачивание фонов
        for i in range(5):
            prompt = urllib.parse.quote(f"abstract technology background, futuristic, 8k, {i}")
            url = f"https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&nologo=true"
            try:
                urllib.request.urlretrieve(url, f"bg_{i}.jpg")
            except:
                subprocess.run(["ffmpeg", "-f", "lavfi", "-i", "color=c=0x111827:s=1080x1920:d=3", "-frames:v", "1", f"bg_{i}.jpg"])

        # Сборка видео
        subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", "bg_0.jpg", "-loop", "1", "-i", "bg_1.jpg", "-loop", "1", "-i", "bg_2.jpg", "-loop", "1", "-i", "bg_3.jpg", "-loop", "1", "-i", "bg_4.jpg", "-i", "voice.mp3", "-filter_complex", "concat=n=5:v=1:a=0[v]", "-map", "[v]", "-map", "5:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-shortest", "out.mp4"], check=True)
        
    except Exception:
        send_telegram_msg(traceback.format_exc())

if __name__ == "__main__":
    asyncio.run(main())
