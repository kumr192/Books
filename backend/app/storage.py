import json
import shutil
from pathlib import Path

from app.config import settings


def job_dir(job_id: str) -> Path:
    d = settings.data_dir / job_id
    d.mkdir(parents=True, exist_ok=True)
    return d


def input_path(job_id: str) -> Path:
    return job_dir(job_id) / "input.m4a"


def wav_path(job_id: str) -> Path:
    return job_dir(job_id) / "audio.wav"


def transcript_path(job_id: str) -> Path:
    return job_dir(job_id) / "transcript.json"


def result_path(job_id: str) -> Path:
    return job_dir(job_id) / "result.json"


def write_result(job_id: str, payload: dict) -> None:
    result_path(job_id).write_text(json.dumps(payload, ensure_ascii=False, indent=2))


def read_result(job_id: str) -> dict | None:
    p = result_path(job_id)
    if not p.exists():
        return None
    return json.loads(p.read_text())


def delete_audio(job_id: str) -> None:
    for p in (input_path(job_id), wav_path(job_id)):
        if p.exists():
            p.unlink()


def purge_job(job_id: str) -> None:
    d = settings.data_dir / job_id
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
