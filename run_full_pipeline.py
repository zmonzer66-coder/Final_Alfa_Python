import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

pipelines = [
    ("Zahraa", ROOT / "zahraa", "run_zahraa_pipeline.py"),
    ("Waed", ROOT / "waed", "run_pipeline.py"),
]

for name, folder, script in pipelines:
    script_path = folder / script

    if not script_path.exists():
        raise FileNotFoundError(f"Missing pipeline: {script_path}")

    print(f"\n===== RUNNING {name.upper()} PIPELINE =====")

    subprocess.run(
        [sys.executable, script],
        cwd=folder,
        check=True
    )

print("\n===== FULL ALFA PIPELINE COMPLETED =====")
