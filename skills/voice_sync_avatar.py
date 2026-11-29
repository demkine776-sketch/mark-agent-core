import json
import os
import subprocess
import sys
import urllib.request
import py_compile

def log_error(msg: str):
    print(f"ERROR: {msg}")
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if token and chat_id:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": f"Error: {msg}"}).encode("utf-8")
        try: urllib.request.urlopen(urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}), timeout=5)
        except: pass

def stage_1_script():
    return os.environ.get("VIDEO_SCRIPT", "Автоматизация контента работает.")

def stage_2_voice(text: str, out_mp3: str):
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "gTTS"], check=True, capture_output=True)
        from gtts import gTTS
        tts = gTTS(text=text, lang='ru')
        tts.save(out_mp3)
    except Exception as e:
        print(f"gTTS failed: {e}, using fallback")
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "5", "-c:a", "libmp3lame", out_mp3], check=True)

def stage_3_video(text: str, audio: str, out_mp4: str):
    # geq uses lowercase x, y, t
    vf = (
        "geq=lum='(255*(x/w))*(t/5)':a=255,"
        "drawtext=text='{}':fontcolor=white:fontsize=48:box=1:boxcolor=black@0.5:boxborderw=10:x=(w-text_w)/2:y=h*0.8".format(text.replace("'", ""))
    )
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", "nullsrc=s=1080x1920:r=24",
        "-i", audio, "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out_mp4
    ], check=True)
    if not os.path.exists(out_mp4): raise Exception("Video generation failed")

def stage_4_send(out_mp4: str):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    size = os.path.getsize(out_mp4)
    subprocess.run([
        "curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{token}/sendVideo",
        "-F", f"chat_id={chat_id}",
        "-F", f"video=@{out_mp4}",
        "-F", f"caption=Success! Size: {size} bytes"
    ], check=True)

def main():
    try:
        script = stage_1_script()
        stage_2_voice(script, "voice.mp3")
        stage_3_video(script, "voice.mp3", "out.mp4")
        stage_4_send("out.mp4")
    except Exception as e:
        log_error(str(e))
        sys.exit(1)

if __name__ == "__main__":
    py_compile.compile("skills/voice_sync_avatar.py")
    main()
