import os
import json
import urllib.request
import subprocess
import traceback

def send_telegram(message):
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    if token and chat_id:
        msg = message.replace('<', '').replace('>', '')[:4000]
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": msg}).encode('utf-8')
        urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}))

try:
    # 1. Audio Generation
    audio_file = "voice.mp3"
    api_url = "https://router.huggingface.co/hf-inference/models/facebook/mms-tts-rus"
    headers = {"Authorization": f"Bearer {os.getenv('HUGGINGFACE_API_TOKEN')}"}
    data = json.dumps({"inputs": "Привет, это тест системы."}).encode('utf-8')
    
    success = False
    try:
        req = urllib.request.Request(api_url, data=data, headers=headers)
        with urllib.request.urlopen(req) as response:
            content = response.read()
            if len(content) > 5000:
                with open(audio_file, "wb") as f: f.write(content)
                success = True
    except: pass

    if not success:
        subprocess.run(["ffmpeg", "-f", "lavfi", "-i", "sine=frequency=440:duration=12", "-ar", "44100", "-y", audio_file], check=True)

    # 2. Video Assembly (simplified example)
    # Ensure background exists
    bg_file = "bg.mp4"
    subprocess.run(["ffmpeg", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:d=12", "-y", bg_file], check=True)
    
    # Final assembly
    subprocess.run([
        "ffmpeg", "-i", bg_file, "-i", audio_file,
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,drawtext=text='Test':fontsize=50:fontcolor=white:x=(w-text_w)/2:y=(h-text_h)/2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-shortest", "-y", "out.mp4"
    ], check=True)

except Exception as e:
    send_telegram(f"Error: {traceback.format_exc()}")
