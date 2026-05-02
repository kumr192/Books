from typing import Literal

from pydantic import BaseModel

JobState = Literal["queued", "processing", "done", "error"]
Stage = Literal["queued", "normalizing", "transcribing", "simplifying", "verifying", "done"]


class JobCreated(BaseModel):
    job_id: str
    state: JobState = "queued"


class JobStatus(BaseModel):
    job_id: str
    state: JobState
    stage: Stage
    progress: int  # 0-100
    message: str = ""


class JobResult(BaseModel):
    job_id: str
    transcript: str
    simplified: str
    fk_grade: float
    consistency_score: float
    audio_seconds: float
    processing_seconds: float
