import os
import requests
import json
import ast

def log_to_supabase(platform, status, url=""):
    sub_url = os.environ.get("SUPABASE_URL")
    sub_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not sub_url or not sub_key:
        return "Supabase credentials missing"
    headers = {"apikey": sub_key, "Authorization": f"Bearer {sub_key}", "Content-Type": "application/json"}
    payload = {"platform": platform, "status": status, "url": url}
    try:
        r = requests.post(f"{sub_url}/rest/v1/posts_history", json=payload, headers=headers, timeout=10)
        return f"Logged: {r.status_code}"
    except Exception as e:
        return f"Supabase log error: {e}"

def publish_youtube_shorts(video_path, title, description):
    token = os.environ.get("YOUTUBE_REFRESH_TOKEN")
    if not token:
        return "SKIPPED: no credentials"
    return "SKIPPED: YouTube upload requires OAuth flow"

def publish_instagram_reels(video_url, caption):
    ig_id = os.environ.get("IG_USER_ID")
    token = os.environ.get("IG_ACCESS_TOKEN")
    if not ig_id or not token:
        return "SKIPPED: no credentials"
    try:
        url = f"https://graph.facebook.com/v21.0/{ig_id}/media"
        r = requests.post(url, data={"media_type": "REELS", "video_url": video_url, "caption": caption, "access_token": token}, timeout=15)
        res = r.json()
        if "id" in res:
            creation_id = res["id"]
            pub_url = f"https://graph.facebook.com/v21.0/{ig_id}/media_publish"
            r2 = requests.post(pub_url, data={"creation_id": creation_id, "access_token": token}, timeout=15)
            return f"OK: {r2.json().get('id', 'published')}"
        return f"ERROR: {res}"
    except Exception as e:
        return f"ERROR: {e}"

def publish_x(video_path, text):
    key = os.environ.get("X_API_KEY")
    if not key:
        return "SKIPPED: no credentials"
    return "SKIPPED: X upload requires OAuth 1.0a / 2.0 signatures"

def run_autopost_pipeline(video_path, meta):
    title = meta.get("title", "AI Reels")
    desc = meta.get("description", "AI Generated Reels")
    video_url = meta.get("video_url", "")
    
    yt_res = publish_youtube_shorts(video_path, title, desc)
    log_to_supabase("YouTube", yt_res)
    
    ig_res = publish_instagram_reels(video_url, desc)
    log_to_supabase("Instagram", ig_res)
    
    x_res = publish_x(video_path, title)
    log_to_supabase("X", x_res)
    
    return f"Publish Report: YT={yt_res} | IG={ig_res} | X={x_res}"

if __name__ == "__main__":
    report = run_autopost_pipeline("final_reel.mp4", {"title": "Test Reel", "description": "AI Test"})
    print(report)
