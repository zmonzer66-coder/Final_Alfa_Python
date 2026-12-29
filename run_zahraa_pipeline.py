import subprocess
import sys
from pathlib import Path

print("\n===== ZAHRAA'S AI PIPELINE =====\n")

# Project folders
data_folder = Path("data")
images_folder = Path("images")
videos_folder = Path("videos")
audio_folder = Path("audio")
outputs_folder = Path("outputs")
transcripts_folder = outputs_folder / "transcripts"

# Step 1: Data Collection
if not (data_folder / "alfa_posts.json").exists():
    print("\nStep 1: Collecting Alfa data...")
    subprocess.run([sys.executable, "collect_data.py"], check=True)
else:
    print("\nStep 1: Data already collected. Skipping.")

# Step 2: Image Object Detection
if not (outputs_folder / "image_objects.json").exists():
    print("\nStep 2: Running DETR Object Detection...")
    subprocess.run([sys.executable, "detect_objects.py"], check=True)
else:
    print("\nStep 2: Object detection results already exist. Skipping.")

# Step 3: Audio Extraction
video_files = list(videos_folder.glob("*.mp4"))
audio_files = list(audio_folder.glob("*.wav"))

if len(audio_files) < len(video_files):
    print("\nStep 3: Extracting audio from videos...")
    subprocess.run([sys.executable, "extract_audio.py"], check=True)
else:
    print("\nStep 3: Audio files already extracted. Skipping.")

# Step 4: Speech-to-Text
audio_files = list(audio_folder.glob("*.wav"))
transcript_files = list(transcripts_folder.glob("*.txt"))

if (len(transcript_files) < len(audio_files)
        or not (outputs_folder / "transcripts.csv").exists()):
    print("\nStep 4: Running Whisper Medium...")
    subprocess.run([sys.executable, "transcribe_audio.py"], check=True)
else:
    print("\nStep 4: Transcripts already exist. Skipping.")

print("\n===== ZAHRAA'S PIPELINE COMPLETED =====")