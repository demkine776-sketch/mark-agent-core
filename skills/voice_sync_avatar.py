import json
import os
import subprocess
import sys
import traceback
import urllib.error
import urllib.request


def tg_send_text(text: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        return
    clean = text.replace("<", " ").replace(">", " ")[:3800]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = json.dumps({"chat_id": chat_id, "text": clean}).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20):
            pass
    except Exception:
        pass


def tg_send_video(path: str) -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id or not os.path.exists(path):
        return
    boundary = "----MarkBoundary776"
    filename = os.path.basename(path)
    with open(path, "rb") as f:
        file_bytes = f.read()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n{chat_id}\r\n'
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="video"; filename="{filename}"\r\n'
        f"Content-Type: video/mp4\r\n\r\n"
    ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")
    url = f"https://api.telegram.org/bot{token}/sendVideo"
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60):
            pass
    except Exception:
        pass


def make_fallback_mp3(out_mp3: str, seconds: int = 12) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono",
            "-t", str(seconds),
            "-c:a", "libmp3lame", "-b:a", "128k",
            out_mp3,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def make_voice(script_text: str, out_mp3: str) -> None:
    hf_token = os.environ.get("HUGGINGFACE_API_TOKEN", "").strip()
    if hf_token:
        url = "https://router.huggingface.co/hf-inference/models/facebook/mms-tts-rus"
        payload = json.dumps({"inputs": script_text}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={
                "Authorization": f"Bearer {hf_token}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                raw = resp.read()
            if raw and len(raw) > 2000 and not raw.lstrip().startswith(b"{"):
                raw_in = out_mp3 + ".raw"
                with open(raw_in, "wb") as f:
                    f.write(raw)
                conv = subprocess.run(
                    ["ffmpeg", "-y", "-i", raw_in, "-ar", "44100", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "128k", out_mp3],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if conv.returncode == 0 and os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 2000:
                    return
        except Exception:
            pass
    make_fallback_mp3(out_mp3, seconds=12)


def escape_drawtext(text: str) -> str:
    safe = "".join(ch if (32 <= ord(ch) < 127 or 1040 <= ord(ch) <= 1103 or ord(ch) in (1025, 1105)) else " " for ch in text)
    return safe.replace("\\", "").replace(":", " ").replace("'", "").replace('"', "").strip()[:80] or "AI Shorts"
