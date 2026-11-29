import os
import requests
from skills import trend_script_scout, faceless_trend_video

def run_pipeline():
    try:
        topic = trend_script_scout.fetch_ai_trends(1) or ["AI Trends 2026"]
        script = trend_script_scout.generate_avatar_script(topic[0])
        faceless_trend_video.build_faceless_reel(script, output_path="out.mp4")
        
        with open("out.mp4", "rb") as f:
            requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendVideo", 
                          data={"chat_id": os.environ['TELEGRAM_CHAT_ID'], "caption": "Ролик готов!"},
                          files={"video": f})
    except Exception as e:
        requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage", 
                      data={"chat_id": os.environ['TELEGRAM_CHAT_ID'], "text": f"Error: {str(e)}"})

if __name__ == "__main__":
    run_pipeline()
