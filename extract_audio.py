import subprocess
from pathlib import Path

videos_folder = Path("videos")
audio_folder = Path("audio")

audio_folder.mkdir(exist_ok=True)

for video in videos_folder.glob("*.mp4"):
    output_audio = audio_folder / f"{video.stem}.wav"

    command = [
        "ffmpeg",
        "-i", str(video),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-y", str(output_audio)
    ]

    subprocess.run(command, check=True)

    print(f"Audio extracted: {output_audio.name}")

print("Audio extraction completed!")