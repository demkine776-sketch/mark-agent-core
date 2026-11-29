import os
import subprocess
import ast
from pathlib import Path
from gradio_client import Client, handle_file
from huggingface_hub import HfApi

def generate_voice_and_subs(text, voice="ru-RU-SvetlanaNeural", audio_out="voice.mp3", subs_out="subs.srt"):
    subprocess.run(["edge-tts", "--voice", voice, "--rate=+5%", "--text", text, "--write-media", audio_out, "--write-subtitles", subs_out], check=True)

def animate_avatar(image_path, audio_path, output_video="avatar_raw.mp4"):
    hf_token = os.environ.get("HUGGINGFACE_API_TOKEN")
    errors = []
    spaces = [
        ("vinthony/SadTalker", "/test", {"source_image": handle_file(image_path), "driven_audio": handle_file(audio_path), "preprocess": "crop", "still_mode": True, "use_enhancer": False, "batch_size": 1, "size_of_image": 256, "pose_style": 0}),
        ("OpenTalker/SadTalker", "/test", {"source_image": handle_file(image_path), "driven_audio": handle_file(audio_path), "preprocess": "crop", "still_mode": True, "use_enhancer": False, "batch_size": 1, "size_of_image": 256, "pose_style": 0})
    ]
    # ... (rest of the logic)
