import os
import sys
import json
import time
import random
import re
import traceback
import urllib.request
import urllib.parse
import subprocess

def send_tg(text):
    t = os.environ.get("TELEGRAM_BOT_TOKEN")
    c = os.environ.get("TELEGRAM_CHAT_ID")
    if t and c:
        try:
            data = json.dumps({"chat_id": c, "text": text[:3500]}).encode("utf-8")
            req = urllib.request.Request(
                f"https://api.telegram.org/bot{t}/sendMessage",
                data=data,
                headers={"Content-Type": "application/json"}
            )
            urllib.request.urlopen(req, timeout=10)
        except Exception as e:
            print(f"TG notify error: {e}")

def get_trend_topic():
    # 1. Попытка через YouTube RSS search / тренды ИИ
    yt_urls = [
        "https://www.youtube.com/feeds/videos.xml?search_query=artificial+intelligence+tools+2026",
        "https://www.youtube.com/feeds/videos.xml?search_query=нейросети+новости+2026"
    ]
    for url in yt_urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                xml_data = r.read().decode("utf-8", errors="ignore")
                titles = re.findall(r"<title>([^<]+)</title>", xml_data)
                valid = [t for t in titles if "YouTube" not in t and len(t) > 15]
                if valid:
                    return valid[0]
        except Exception:
            pass

    # 2. Фолбэк на Reddit Artificial Hot
    try:
        req = urllib.request.Request(
            "https://www.reddit.com/r/artificial/hot.json?limit=5",
            headers={"User-Agent": "MarkAgent/1.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode())
            title = data["data"]["children"][0]["data"]["title"]
            return title
    except Exception:
        pass

    return "Новый прорыв в сфере генеративного искусственного интеллекта и автономных агентов 2026 года"

def rewrite_with_llm(trend_title):
    groq_key = os.environ.get("GROQ_API_KEY")
    hf_token = os.environ.get("HUGGINGFACE_API_TOKEN")

    prompt_instruction = f"""
Ты топовый сценарист вирусных YouTube Shorts и Reels про технологии.
Тема: "{trend_title}".
Создай:
1. Вирусный сценарий на русском языке ровно на 30-35 секунд (мощный хук в начале, 3 коротких захватывающих факта, призыв к действию в конце). Текст должен читаться легко без сложных спецсимволов.
2. Ровно 6 промптов для генерации вертикальных визуалов (9:16) на английском языке в стиле cyberpunk cinematic 8k neon.

Верни строго чистый JSON без markdown-разметки:
{{
  "hook": "...",
  "script": "...",
  "prompts": ["p1", "p2", "p3", "p4", "p5", "p6"]
}}
"""

    if groq_key:
        try:
            req_data = json.dumps({
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {"role": "system", "content": "Return only valid JSON without formatting or markdown."},
                    {"role": "user", "content": prompt_instruction}
                ],
                "temperature": 0.7
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=req_data,
                headers={
                    "Authorization": f"Bearer {groq_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "MarkAgent/1.0"
                }
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                result = json.loads(resp.read().decode())
                content = result["choices"][0]["message"]["content"].strip()
                content = re.sub(r"^```(?:json)?", "", content, flags=re.MULTILINE)
                content = re.sub(r"```$", "", content, flags=re.MULTILINE).strip()
                parsed = json.loads(content)
                if "script" in parsed and len(parsed.get("prompts", [])) >= 6:
                    return parsed["script"], parsed["prompts"][:6]
        except Exception as e:
            print(f"Groq API fallback: {e}")

    if hf_token:
        try:
            req_data = json.dumps({
                "inputs": prompt_instruction,
                "parameters": {"max_new_tokens": 500, "return_full_text": False}
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3",
                data=req_data,
                headers={"Authorization": f"Bearer {hf_token}", "Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                res = json.loads(resp.read().decode())
                txt = res[0].get("generated_text", "")
                m = re.search(r"\{.*\}", txt, re.DOTALL)
                if m:
                    parsed = json.loads(m.group(0))
                    if "script" in parsed and len(parsed.get("prompts", [])) >= 6:
                        return parsed["script"], parsed["prompts"][:6]
        except Exception as e:
            print(f"HF API fallback: {e}")

    # Надежный встроенный фолбэк сценария
    default_script = (
        f"Внимание, это полностью меняет правила игры. {trend_title[:70]}. "
        "Первое: скорость работы нейросетей выросла в десять раз. "
        "Второе: рутинные задачи теперь выполняются автономными агентами за секунды. "
        "Третье: порог входа стал нулевым. "
        "Сохраняй это видео и подписывайся, чтобы быть на шаг впереди всех!"
    )
    default_prompts = [
        "futuristic glowing AI core inside cybernetic server room vertical 9:16 octane render",
        "humanoid robot thinking holographic digital data stream vertical 9:16 cinematic lighting",
        "ultra modern developer workspace multiple glowing code screens vertical 9:16 neon",
        "digital autonomous agents network connecting global nodes vertical 9:16 8k",
        "speed of light fiber optics data transfer glowing futuristic background vertical 9:16",
        "creative artificial intelligence brain explosion colorful nebula particles vertical 9:16"
    ]
    return default_script, default_prompts

def generate_silero_tts(text, output_file="voice.mp3"):
    print("Generating voice with local Silero TTS...")
    try:
        import torch
    except ImportError:
        print("Installing torch for Silero TTS...")
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cpu"],
            check=True
        )
        import torch

    device = torch.device("cpu")
    torch.set_num_threads(4)

    model_path = "silero_v4_ru.pt"
    if not os.path.exists(model_path):
        print("Downloading Silero v4 RU model...")
        urllib.request.urlretrieve("https://models.silero.ai/models/tts/ru/v4_ru.pt", model_path)

    model = torch.package.PackageImporter(model_path).load_pickle("tts_models", "model")
    model.to(device)

    # Очистка текста от запрещенных для silero символов
    clean_text = re.sub(r"[^а-яА-ЯёЁa-zA-Z0-9\s.,!?-]", "", text)
    # Silero лимит ~1000 символов, делим если нужно
    sentences = re.split(r"(?<=[.!?]) +", clean_text)
    chunks = []
    curr = ""
    for s in sentences:
        if len(curr) + len(s) < 400:
            curr += " " + s
        else:
            if curr.strip():
                chunks.append(curr.strip())
            curr = s
    if curr.strip():
        chunks.append(curr.strip())

    pcm_parts = []
    for chunk in chunks:
        if not chunk.strip():
            continue
        audio_tensor = model.apply_tts(text=chunk, speaker="aidar", sample_rate=48000)
        pcm_bytes = (audio_tensor * 32767).clamp(-32768, 32767).to(torch.int16).numpy().tobytes()
        pcm_parts.append(pcm_bytes)

    full_pcm = b"".join(pcm_parts)

    cmd = [
        "ffmpeg", "-y", "-f", "s16le", "-ar", "48000", "-ac", "1",
        "-i", "pipe:0", "-c:a", "libmp3lame", "-b:a", "192k", output_file
    ]
    subprocess.run(cmd, input=full_pcm, check=True)
    print(f"TTS ready: {output_file}, size: {os.path.getsize(output_file)} bytes")

def get_audio_duration(file_path):
    try:
        cmd = [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", file_path
        ]
        out = subprocess.check_output(cmd).decode().strip()
        return float(out)
    except Exception:
        return 32.0

def download_images(prompts):
    print("Downloading 6 images from Pollinations...")
    images = []
    for idx, prompt in enumerate(prompts):
        filename = f"scene_{idx}.jpg"
        seed = random.randint(10000, 999999)
        encoded_prompt = urllib.parse.quote(f"{prompt}, vertical 9:16, wallpaper, high quality, cinematic lighting")
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1920&nologo=true&seed={seed}"
        
        success = False
        for attempt in range(3):
            try:
                time.sleep(3)  # Пауза 3 сек между запросами
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
                with urllib.request.urlopen(req, timeout=25) as r:
                    content = r.read()
                    if len(content) > 5000:
                        with open(filename, "wb") as f:
                            f.write(content)
                        images.append(filename)
                        success = True
                        print(f"Downloaded scene {idx+1}/6 (seed={seed})")
                        break
            except Exception as e:
                print(f"Pollinations retry {attempt+1} for scene {idx}: {e}")
                time.sleep(2)

        if not success:
            # Генерация красивого стилизованного градиента через ffmpeg (никаких черных экранов)
            color_palettes = ["0x0a192f", "0x1e1b4b", "0x311042", "0x0f172a", "0x172554", "0x2e1065"]
            bg_col = color_palettes[idx % len(color_palettes)]
            subprocess.run([
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", f"color=c={bg_col}:s=1080x1920:d=1",
                "-frames:v", "1", filename
            ], check=True)
            images.append(filename)
            print(f"Scene {idx+1}/6 generated via high-end color gradient")

    return images

def create_subtitles(script, total_duration, ass_path="subs.ass"):
    # Создаем субтитры ASS с крупным шрифтом и контрастной обводкой
    words = script.split()
    groups = []
    group_size = 4
    for i in range(0, len(words), group_size):
        groups.append(" ".join(words[i:i+group_size]))

    num_groups = len(groups)
    dur_per_group = total_duration / max(num_groups, 1)

    def format_time(sec):
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        cs = int((sec - int(sec)) * 100)
        return f"{h:01d}:{m:02d}:{s:02d}.{cs:02d}"

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,68,&H0000FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,6,2,2,60,60,450,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for i, g in enumerate(groups):
        st = format_time(i * dur_per_group)
        et = format_time(min((i + 1) * dur_per_group, total_duration))
        text_line = g.upper()
        events.append(f"Dialogue: 0,{st},{et},Default,,0,0,0,,{text_line}")

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events))
    return ass_path

def assemble_video(images, audio_file, script, output_file="out.mp4"):
    print("Assembling final Ken Burns video...")
    total_dur = get_audio_duration(audio_file)
    dur_per_scene = total_dur / len(images)
    fps = 25
    scene_clips = []

    # 1. Ken Burns зум для каждого изображения
    for idx, img in enumerate(images):
        clip_out = f"clip_{idx}.mp4"
        frames = int(dur_per_scene * fps)
        # Плавный зум
        zoom_filter = (
            f"zoompan=z='min(zoom+0.0012,1.25)':d={frames}:"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps={fps},"
            f"format=yuv420p"
        )
        cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", img,
            "-vf", zoom_filter,
            "-t", f"{dur_per_scene:.2f}",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
            clip_out
        ]
        subprocess.run(cmd, check=True)
        scene_clips.append(clip_out)

    with open("clips.txt", "w") as f:
        for c in scene_clips:
            f.write(f"file '{c}'\n")

    # Склейка видеоряда
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "clips.txt",
        "-c", "copy", "raw_concat.mp4"
    ], check=True)

    # Создание субтитров
    ass_file = create_subtitles(script, total_dur)

    # Финальное сведение с аудио и субтитрами
    final_cmd = [
        "ffmpeg", "-y",
        "-i", "raw_concat.mp4",
        "-i", audio_file,
        "-vf", f"subtitles={ass_file}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", output_file
    ]
    subprocess.run(final_cmd, check=True)
    print(f"Video assembly complete: {output_file}")

def main():
    try:
        print("=== Mark Agent: AI Trend Scout & Video Pipeline Started ===")
        topic = get_trend_topic()
        print(f"Discovered trend topic: {topic}")

        script, prompts = rewrite_with_llm(topic)
        print("Script generated successfully.")

        generate_silero_tts(script, "voice.mp3")
        images = download_images(prompts)
        assemble_video(images, "voice.mp3", script, "out.mp4")

        with open("status.txt", "w", encoding="utf-8") as f:
            f.write(f"Trend: {topic[:100]}\nScript: {script[:200]}")

        print("=== Mark Agent Pipeline Completed Successfully ===")
    except Exception:
        err = traceback.format_exc()
        print("Error encountered:", err)
        send_tg(err)
        sys.exit(1)

if __name__ == "__main__":
    main()
