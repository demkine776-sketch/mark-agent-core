import sys, os, shutil, traceback, requests
sys.path.insert(0, os.getcwd())

from skills import trend_script_scout, faceless_trend_video

def run_pipeline():
    try:
        topic = trend_script_scout.fetch_ai_trends(1) or ["AI Trends 2026"]
        script_data = trend_script_scout.generate_avatar_script(topic[0])
        script_text = script_data["script"] if isinstance(script_data, dict) else str(script_data)
        
        faceless_trend_video.build_faceless_reel(script_text, output_path="out.mp4")
        if os.path.exists("final_reel.mp4") and not os.path.exists("out.mp4"):
            shutil.copy("final_reel.mp4", "out.mp4")
            
    except Exception:
        err = traceback.format_exc()
        with open("run.log", "w") as f:
            f.write(err)
        requests.post(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage", 
                      data={"chat_id": os.environ["TELEGRAM_CHAT_ID"], "text": err[:3500]})

if __name__ == "__main__":
    run_pipeline()
