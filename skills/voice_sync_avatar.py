import os
import subprocess
import traceback
import json
import urllib.request

def send_to_telegram(text=None, video_path=None):
    token = os.environ.get('TELEGRAM_BOT_TOKEN')
    chat_id = os.environ.get('TELEGRAM_CHAT_ID')
    if not token or not chat_id:
        return
    
    try:
        if video_path and os.path.exists(video_path) and os.path.getsize(video_path) > 1000:
            url = f"https://api.telegram.org/bot{token}/sendVideo"
            subprocess.run(['curl', '-F', f'chat_id={chat_id}', '-F', f'video=@{video_path}', url], capture_output=True)
        elif text:
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            text = text.replace('<', '').replace('>', '')
            data = json.dumps({'chat_id': chat_id, 'text': text[:4000]}).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            urllib.request.urlopen(req)
    except Exception as e:
        print(f"Failed to send to Telegram: {e}")

try:
    found_files = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".mp4"):
                found_files.append(os.path.join(root, file))
    
    target_file = 'out.mp4'
    if os.path.exists(target_file) and os.path.getsize(target_file) > 1000:
        send_to_telegram(video_path=target_file)
    elif found_files:
        send_to_telegram(video_path=found_files[0])
    else:
        raise FileNotFoundError(f"out.mp4 not found. Searched in current dir. Files found: {found_files}")

except Exception:
    err = traceback.format_exc().replace('<', '').replace('>', '')
    send_to_telegram(text=f"Error in voice_sync_avatar: {err}")
