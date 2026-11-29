import json
import os
import subprocess
import sys
import urllib.request

def tg_send_text(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id: return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": text[:3800]}).encode("utf-8")
    try:
        urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}), timeout=10)
    except: pass

def tg_send_video(path: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id or not os.path.exists(path): return
    subprocess.run([
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{token}/sendVideo",
        "-F", f"chat_id={chat_id}",
        "-F", f"video=@{path}"
    ], check=True)

def make_voice(text: str, out_mp3: str):
    # Установка gTTS через pip, если нет
    subprocess.run([sys.executable, "-m", "pip", "install", "gTTS"], check=True)
    try:
        from gtts import gTTS
        tts = gTTS(text=text, lang='ru')
        tts.save(out_mp3)
    except Exception:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "12", "-c:a", "libmp3lame", out_mp3], check=True)

def main():
    text = os.environ.get("VIDEO_SCRIPT", "Автоматизация контента работает.")
    out_mp3 = "voice.mp3"
    out_mp4 = "out.mp4"
    
    make_voice(text, out_mp3)
    
    # Генерируем динамичный фон: градиент или шум
    vf = (
        "geq=lum='(P(X,Y)+(T*20))%255':a=255,"
        "drawtext=text='{}':fontcolor=white:fontsize=48:box=1:boxcolor=black@0.5:boxborderw=10:x=(w-text_w)/2:y=h*0.8".format(text.replace("'", ""))
    )
    
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "nullsrc=s=1080x1920:r=24",
        "-i", out_mp3, "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out_mp4
    ], check=True)
    
    tg_send_video(out_mp4)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        tg_send_text(f"Error: {str(e)}")
        sys.exit(1)
