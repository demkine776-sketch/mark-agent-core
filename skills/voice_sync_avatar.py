import sys
import os
import shutil
import traceback
import urllib.request
import urllib.parse
import json

# Add current script directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def send_telegram_msg(text):
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not bot_token or not chat_id:
        return
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = json.dumps({"chat_id": chat_id, "text": text[:4000]}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as response:
            pass
    except Exception as e:
        print(f"Failed to send TG message: {e}")

def run_pipeline():
    try:
        import trend_script_scout
        import faceless_trend_video

        trends = trend_script_scout.fetch_ai_trends(1)
        topic = trends[0] if trends else "AI Trends 2026"
        
        script_res = trend_script_scout.generate_avatar_script(topic)
        if isinstance(script_res, dict):
            script_text = script_res.get("script", str(script_res))
        else:
            script_text = str(script_res)

        out_path = "out.mp4"
        faceless_trend_video.build_faceless_reel(script_text, output_path=out_path)

        if not os.path.exists("out.mp4") and os.path.exists("final_reel.mp4"):
            shutil.copy("final_reel.mp4", "out.mp4")

        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(f"Trend Topic: {topic}\nScript generated and video assembled.")

    except Exception as e:
        err_msg = f"Pipeline Error:\n{traceback.format_exc()}"
        print(err_msg)
        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(err_msg)
        send_telegram_msg(err_msg)

if __name__ == "__main__":
    run_pipeline()
