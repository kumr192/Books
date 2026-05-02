import time
import traceback

from app.pipeline.normalize import normalize_to_wav, probe_duration_seconds
from app.pipeline.score import flesch_kincaid_grade
from app.pipeline.simplify import simplify
from app.pipeline.transcribe import transcribe_wav
from app.pipeline.verify import verify
from app.queue import update_status
from app.storage import (
    delete_audio,
    input_path,
    wav_path,
    write_result,
)

FK_TARGET = 6.0
CONSISTENCY_THRESHOLD = 0.85


def process_job(job_id: str) -> None:
    started = time.time()
    try:
        update_status(job_id, state="processing", stage="normalizing", progress=5)
        src = input_path(job_id)
        wav = wav_path(job_id)
        normalize_to_wav(src, wav)
        audio_seconds = probe_duration_seconds(wav)

        update_status(job_id, state="processing", stage="transcribing", progress=25)
        transcript = transcribe_wav(wav)
        if not transcript.strip():
            raise RuntimeError("Empty transcript - check audio quality")

        update_status(job_id, state="processing", stage="simplifying", progress=60)
        simplified = simplify(transcript)
        fk = flesch_kincaid_grade(simplified)
        if fk > FK_TARGET:
            simplified = simplify(transcript, stricter=True, prior_grade=fk)
            fk = flesch_kincaid_grade(simplified)

        update_status(job_id, state="processing", stage="verifying", progress=85)
        judgment = verify(transcript, simplified)
        if judgment["consistency"] < CONSISTENCY_THRESHOLD:
            simplified = simplify(transcript, stricter=True, prior_grade=fk)
            fk = flesch_kincaid_grade(simplified)
            judgment = verify(transcript, simplified)

        write_result(
            job_id,
            {
                "job_id": job_id,
                "transcript": transcript,
                "simplified": simplified,
                "fk_grade": fk,
                "consistency_score": judgment["consistency"],
                "audio_seconds": audio_seconds,
                "processing_seconds": round(time.time() - started, 2),
            },
        )
        update_status(job_id, state="done", stage="done", progress=100)
        delete_audio(job_id)
    except Exception as exc:
        update_status(
            job_id,
            state="error",
            stage="done",
            progress=100,
            message=f"{type(exc).__name__}: {exc}",
        )
        traceback.print_exc()
        raise
