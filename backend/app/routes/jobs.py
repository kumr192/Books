import uuid
from io import BytesIO

from fastapi import APIRouter, File, HTTPException, Query, Response, UploadFile

from app.config import settings
from app.queue import get_queue, read_status, update_status
from app.render.markdown import render_markdown, render_text
from app.render.pdf import render_pdf
from app.schemas import JobCreated, JobResult, JobStatus
from app.storage import input_path, job_dir, read_result

router = APIRouter(prefix="/jobs", tags=["jobs"])

ALLOWED_EXT = {".m4a", ".mp4", ".m4b"}
ALLOWED_MIME_PREFIXES = ("audio/", "video/mp4")


def _validate_upload(file: UploadFile) -> None:
    name = (file.filename or "").lower()
    if not any(name.endswith(ext) for ext in ALLOWED_EXT):
        raise HTTPException(400, f"Unsupported file extension. Allowed: {sorted(ALLOWED_EXT)}")
    ctype = (file.content_type or "").lower()
    if ctype and not ctype.startswith(ALLOWED_MIME_PREFIXES):
        raise HTTPException(400, f"Unsupported content type: {ctype}")


@router.post("", response_model=JobCreated, status_code=202)
async def create_job(file: UploadFile = File(...)) -> JobCreated:
    _validate_upload(file)

    job_id = uuid.uuid4().hex
    job_dir(job_id)
    dest = input_path(job_id)

    size = 0
    chunk = await file.read(1024 * 1024)
    buf = BytesIO()
    while chunk:
        size += len(chunk)
        if size > settings.max_upload_bytes:
            raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB limit")
        buf.write(chunk)
        chunk = await file.read(1024 * 1024)

    dest.write_bytes(buf.getvalue())
    update_status(job_id, state="queued", stage="queued", progress=0)

    # Lazy import to avoid worker-only deps at API import time.
    from app.worker import process_job

    get_queue().enqueue(process_job, job_id, job_id=job_id, result_ttl=settings.retention_seconds)

    return JobCreated(job_id=job_id)


@router.get("/{job_id}", response_model=JobStatus)
def get_job(job_id: str) -> JobStatus:
    status = read_status(job_id)
    if not status:
        raise HTTPException(404, "Job not found")
    return JobStatus(
        job_id=job_id,
        state=status["state"],
        stage=status["stage"],
        progress=status["progress"],
        message=status.get("message", ""),
    )


@router.get("/{job_id}/result", response_model=JobResult)
def get_result(job_id: str) -> JobResult:
    payload = read_result(job_id)
    if not payload:
        raise HTTPException(404, "Result not ready")
    return JobResult(**payload)


@router.get("/{job_id}/download")
def download(job_id: str, fmt: str = Query("txt", pattern="^(txt|md|pdf)$")) -> Response:
    payload = read_result(job_id)
    if not payload:
        raise HTTPException(404, "Result not ready")

    if fmt == "txt":
        body = render_text(payload)
        return Response(body, media_type="text/plain", headers={
            "Content-Disposition": f'attachment; filename="clearcast-{job_id}.txt"'
        })
    if fmt == "md":
        body = render_markdown(payload)
        return Response(body, media_type="text/markdown", headers={
            "Content-Disposition": f'attachment; filename="clearcast-{job_id}.md"'
        })
    pdf_bytes = render_pdf(payload)
    return Response(pdf_bytes, media_type="application/pdf", headers={
        "Content-Disposition": f'attachment; filename="clearcast-{job_id}.pdf"'
    })
