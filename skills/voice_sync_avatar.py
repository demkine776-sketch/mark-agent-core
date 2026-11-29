import json
import os
import subprocess
import sys
import traceback
import urllib.request

def tg_send_text(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id: return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": text[:3800]}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10): pass
    except: pass

def tg_send_video(path: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id or not os.path.exists(path): return
    boundary = "----MarkBoundary776"
    with open(path, "rb") as f: file_bytes = f.read()
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"chat_id\"\r\n\r\n{chat_id}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"video\"; filename=\"out.mp4\"\r\n"
        f"Content-Type: video/mp4\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendVideo", data=body, 
                                 headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60): pass
    except: pass

def main():
    script = os.environ.get("VIDEO_SCRIPT", "Автоматизация контента работает.")
    voice_mp3 = "voice.mp3"
    # Fallback audio
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "12", "-c:a", "libmp3lame", voice_mp3], check=True)
    
    # Video assembly
    vf = "drawtext=text='AI Shorts':fontcolor=white:fontsize=42:x=(w-text_w)/2:y=h*0.8"
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x1e293b:s=1080x1920:r=24", "-i", voice_mp3, 
                    "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-shortest", "out.mp4"], check=True)
    
    if os.path.exists("out.mp4"):
        tg_send_video("out.mp4")
    else:
        tg_send_text("Error: out.mp4 not created.")

if __name__ == "__main__":
    try: main()
    except Exception as e: tg_send_text(f"Failed: {str(e)}")
