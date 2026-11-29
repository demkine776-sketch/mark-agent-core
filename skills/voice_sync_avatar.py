import os, json, subprocess, traceback, urllib.request, urllib.parse, random, wave, struct

# Загрузка torch внутри функции, чтобы избежать ошибок импорта на уровне модуля
def get_torch():
    import torch
    return torch

def send_tg(text):
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if t and c:
        data = json.dumps({"chat_id": c, "text": text[:3500]}).encode("utf-8")
        req = urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req)

def get_ai_trend():
    return "ИИ-агенты теперь работают автономно 24/7. Это меняет всё. Подписывайся!"

def make_voice(text):
    torch = get_torch()
    model, _ = torch.hub.load(repo_or_dir='snakers4/silero-models', model='silero_tts', language='ru', speaker='aidar', force_reload=False)
    audio = model.apply_tts(text=text, speaker='aidar', sample_rate=48000)
    samples = (audio.clamp(-1, 1) * 32767).to(torch.int16).tolist()
    
    with wave.open("voice.wav", "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(48000)
        wav_file.writeframes(struct.pack('<' + 'h'*len(samples), *samples))
    
    subprocess.run(["ffmpeg", "-y", "-i", "voice.wav", "voice.mp3"], check=True)

def main():
    try:
        script = get_ai_trend()
        make_voice(script)
        imgs = []
        for i in range(6):
            fn = f"img_{i}.jpg"
            seed = random.randint(1000, 9999)
            url = f"https://image.pollinations.ai/prompt/futuristic+ai+tech+vertical+9:16?seed={seed}&nologo=true"
            with urllib.request.urlopen(url) as r:
                with open(fn, "wb") as f: f.write(r.read())
            imgs.append(fn)
        
        with open("list.txt", "w") as f:
            for fn in imgs: f.write(f"file '{fn}'\nduration 5\n")
        
        subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "list.txt", "-i", "voice.mp3", "-vf", "zoompan=z='min(zoom+0.0015,1.5)':d=125:s=1080x1920", "-c:v", "libx264", "-c:a", "aac", "-shortest", "out.mp4"], check=True)
    except Exception:
        send_tg(traceback.format_exc())

if __name__ == "__main__":
    main()