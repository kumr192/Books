import subprocess
from pathlib import Path


def probe_duration_seconds(src: Path) -> float:
    out = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(src),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(out.stdout.strip())


def normalize_to_wav(src: Path, dst: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(src),
            "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
            str(dst),
        ],
        check=True, capture_output=True,
    )
