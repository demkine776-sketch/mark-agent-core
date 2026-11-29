import json
import os
import subprocess
import sys
import traceback
import urllib.request

def tg_send_video(path: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id or not os.path.exists(path): return
    boundary = "----MarkBoundary776"
    filename = os.path.basename(path)
    with open(path, "rb") as f: file_bytes = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="video"; filename="{filename}"\r\n'
        f"Content-Type: video/mp4\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/sendVideo", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST")
    try: urllib.request.urlopen(req, timeout=60)
    except: pass

def make_voice(script_text: str, out_mp3: str) -> None:
    hf_token = os.environ.get("HUGGINGFACE_API_TOKEN", "").strip()
    success = False
    if hf_token:
        try:
            req = urllib.request.Request("https://router.huggingface.co/hf-inference/models/facebook/mms-tts-rus", data=json.dumps({"inputs": script_text}).encode("utf-8"), headers={"Authorization": f"Bearer {hf_token}", "Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp: raw = resp.read()
            if len(raw) > 2000:
                with open("temp.raw", "wb") as f: f.write(raw)
                subprocess.run(["ffmpeg", "-y", "-i", "temp.raw", "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out_mp3], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                success = True
        except: pass
    if not success:
        subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "12", "-c:a", "libmp3lame", "-b:a", "128k", out_mp3], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main() -> None:
    script = os.environ.get("VIDEO_SCRIPT", "Автоматизация контента работает.")
    out_mp4 = "out.mp4"
    make_voice(script, "voice.mp3")
    vf = "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x0f172a"
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=0x1e293b:s=1080x1920:r=24", "-i", "voice.mp3", "-vf", vf, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out_mp4], check=True)
    tg_send_video(out_mp4)

if __name__ == "__main__":
    try: main()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
