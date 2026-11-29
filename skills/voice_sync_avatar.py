import os
import subprocess
import traceback
import urllib.request
import json

def send_telegram(text):
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    if token and chat_id:
        text = text.replace('<', '').replace('>', '')
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = json.dumps({"chat_id": chat_id, "text": text[:4096]}).encode('utf-8')
        urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}))

try:
    # Проверка наличия файла
    files = subprocess.check_output(['find', '.', '-name', '*.mp4']).decode().splitlines()
    if os.path.exists('out.mp4'):
        # Отправка файла (упрощенно через curl, так как нет requests)
        token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        cmd = [
            'curl', '-F', f'chat_id={chat_id}', '-F', 'video=@out.mp4',
            f'https://api.telegram.org/bot{token}/sendVideo'
        ]
        subprocess.run(cmd, check=True)
    else:
        # Логирование ошибки
        log_tail = subprocess.check_output(['tail', '-n', '10', 'debug.log']).decode()
        send_telegram(f"out.mp4 not found. Files: {files}. Log tail: {log_tail}")

except Exception:
    send_telegram(traceback.format_exc())
