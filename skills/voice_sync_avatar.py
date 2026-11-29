import os, sys, json, asyncio, subprocess, traceback, urllib.request, urllib.parse, time
import edge_tts

def send_telegram_msg(text):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if bot_token and chat_id:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text[:3500]}).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
        try: urllib.request.urlopen(req)
        except: pass

async def make_voice(script):
    try:
        await edge_tts.Communicate(script, "ru-RU-DmitryNeural").save("voice.mp3")
        if os.path.exists("voice.mp3") and os.path.getsize("voice.mp3") > 1000: return
    except: pass
    
    # Google TTS fallback
    chunks = [script[i:i+180] for i in range(0, len(script), 180)]
    with open("voice.mp3", "wb") as f:
        for chunk in chunks:
            url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=ru&q={urllib.parse.quote(chunk)}"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            try:
                with urllib.request.urlopen(req) as resp: f.write(resp.read())
            except: pass
            
    if not os.path.exists("voice.mp3") or os.path.getsize("voice.mp3") < 500:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "15", "-q:a", "9", "-acodec", "libmp3lame", "voice.mp3"])

def get_script():
    try:
        req = urllib.request.Request("https://www.reddit.com/r/artificial/hot.json?limit=5", headers={'User-Agent': 'MarkAgent/1.0'})
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            title = data['data']['children'][0]['data']['title']
            return f"{title}. Это меняет правила игры в 2026 году. Узнай подробности прямо сейчас!"
    except:
        return "Три бесплатные нейросети 2026 года, которые заменяют целую команду. Первая делает видео по тексту. Вторая пишет код за секунды. Третья озвучивает ролики живым голосом. Сохраняй!"

def main():
    try:
        script = get_script()
        asyncio.run(make_voice(script))
        
        for i in range(5):
            img_path = f"scene_{i}.jpg"
            prompt = urllib.parse.quote(f"abstract futuristic AI technology, 8k, high quality")
            try:
                urllib.request.urlretrieve(f"https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&nologo=true", img_path)
            except:
                subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x111827:s=1080x1920:d=3", "-frames:v", "1", img_path])
        
        subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", "scene_%d.jpg", "-i", "voice.mp3", "-filter_complex", "[0:v]zoompan=z='min(zoom+0.001,1.5)':d=125:s=1080x1920[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", "-shortest", "out.mp4"])
        with open("status.txt", "w") as f: f.write(script)
    except Exception:
        send_telegram_msg(traceback.format_exc())

if __name__ == "__main__": main()