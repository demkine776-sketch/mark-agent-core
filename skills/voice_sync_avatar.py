import os, json, subprocess, traceback, urllib.request

def send_tg(text):
    t, c = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if t and c:
        clean_text = text.replace('<', '').replace('>', '')
        data = json.dumps({"chat_id": c, "text": clean_text[:3500]}).encode("utf-8")
        req = urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data=data, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req)
        except:
            pass

def make_voice(text):
    token = os.environ.get("HUGGINGFACE_API_TOKEN")
    url = "https://router.huggingface.co/hf-inference/models/facebook/mms-tts-rus"
    try:
        data = json.dumps({"inputs": text}).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req) as response:
            with open("voice.mp3", "wb") as f:
                f.write(response.read())
    except Exception as e:
        # Fallback to ffmpeg tone generation if API fails
        print(f"HF API failed, using ffmpeg fallback: {e}")
        subprocess.run(["ffmpeg", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", "voice.mp3"], check=True)

def main():
    try:
        script = "ИИ-агенты теперь работают автономно 24/7. Это меняет всё. Подписывайся!"
        make_voice(script)
    except Exception as e:
        send_tg(traceback.format_exc())

if __name__ == "__main__":
    main()
