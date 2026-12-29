import whisper
import pandas as pd
import time
from pathlib import Path
import wave

audio_folder = Path("audio")
output_folder = Path("outputs/transcripts")
output_folder.mkdir(parents=True, exist_ok=True)

print("Loading Whisper Medium model...")
model = whisper.load_model("medium", device="cpu")

results = []

for audio_file in audio_folder.glob("*.wav"):
    print(f"\nTranscribing: {audio_file.name}")

    start_time = time.time()

    result = model.transcribe(
        str(audio_file),
        language="ar",
        fp16=False
    )

    processing_time = time.time() - start_time

    with wave.open(str(audio_file), "rb") as audio:
        duration = audio.getnframes() / audio.getframerate()

    transcript = result["text"].strip()

    track_id = audio_file.stem

    transcript_path = output_folder / f"{track_id}.txt"
    transcript_path.write_text(transcript, encoding="utf-8")

    results.append({
        "track_id": track_id,
        "duration_s": round(duration, 2),
        "detected_language": result["language"],
        "model_size": "medium",
        "processing_time_s": round(processing_time, 2)
    })

    print(f"Saved transcript: {track_id}.txt")

df = pd.DataFrame(results)
df.to_csv("outputs/transcripts.csv", index=False, encoding="utf-8-sig")

print("\nWhisper transcription completed!")