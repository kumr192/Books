from pathlib import Path

from openai import OpenAI
from pydub import AudioSegment

from app.config import settings

_CHUNK_MS = 10 * 60 * 1000  # 10 minutes
_MAX_BYTES = 24 * 1024 * 1024  # Whisper API hard limit ~25 MB

_client: OpenAI | None = None


def _client_singleton() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=settings.openai_api_key)
    return _client


def _chunk(wav_path: Path, work_dir: Path) -> list[tuple[Path, float]]:
    """Split a WAV into <=10-minute chunks under the Whisper size limit.
    Returns list of (path, start_seconds)."""
    audio = AudioSegment.from_wav(str(wav_path))
    total_ms = len(audio)
    chunks: list[tuple[Path, float]] = []
    if wav_path.stat().st_size <= _MAX_BYTES and total_ms <= _CHUNK_MS:
        return [(wav_path, 0.0)]

    work_dir.mkdir(parents=True, exist_ok=True)
    idx = 0
    for start in range(0, total_ms, _CHUNK_MS):
        end = min(start + _CHUNK_MS, total_ms)
        seg = audio[start:end]
        out = work_dir / f"chunk_{idx:03d}.wav"
        seg.export(out, format="wav")
        chunks.append((out, start / 1000.0))
        idx += 1
    return chunks


def transcribe_wav(wav_path: Path) -> str:
    client = _client_singleton()
    work_dir = wav_path.parent / "chunks"
    chunks = _chunk(wav_path, work_dir)

    parts: list[str] = []
    for chunk_path, _offset in chunks:
        with open(chunk_path, "rb") as f:
            resp = client.audio.transcriptions.create(
                model=settings.whisper_model,
                file=f,
                response_format="text",
                language="en",
            )
        text = resp if isinstance(resp, str) else getattr(resp, "text", "")
        parts.append(text.strip())

    return "\n\n".join(p for p in parts if p)
