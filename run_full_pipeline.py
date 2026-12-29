import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def find_pipeline(filename):
    matches = list(ROOT.rglob(filename))

    if len(matches) == 0:
        raise FileNotFoundError(f"{filename} was not found.")

    if len(matches) > 1:
        raise RuntimeError(
            f"More than one {filename} was found. "
            "Please keep only one copy."
        )

    return matches[0]


def run_pipeline(name, script, extra_args=None):
    print(f"\n{'=' * 55}")
    print(f"STARTING {name.upper()} PIPELINE")
    print(f"{'=' * 55}\n")

    command = [sys.executable, str(script)]

    if extra_args:
        command.extend(extra_args)

    subprocess.run(
        command,
        cwd=script.parent,
        check=True
    )

    print(f"\n{name} pipeline completed successfully.")


def main():
    zahraa_script = find_pipeline("run_zahraa_pipeline.py")
    waed_script = find_pipeline("run_pipeline.py")

    run_pipeline(
        "Zahraa",
        zahraa_script
    )

    waed_folder = waed_script.parent
    text_results = waed_folder / "outputs" / "text_results.csv"

    if text_results.exists():
        run_pipeline(
            "Waed",
            waed_script,
            ["--report-only"]
        )
    else:
        run_pipeline(
            "Waed",
            waed_script
        )

    print("\n" + "=" * 55)
    print("FULL ALFA PROJECT PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 55)


if __name__ == "__main__":
    main()
