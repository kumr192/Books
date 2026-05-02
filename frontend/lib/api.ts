export type JobState = "queued" | "processing" | "done" | "error";
export type Stage = "queued" | "normalizing" | "transcribing" | "simplifying" | "verifying" | "done";

export interface JobStatus {
  job_id: string;
  state: JobState;
  stage: Stage;
  progress: number;
  message: string;
}

export interface JobResult {
  job_id: string;
  transcript: string;
  simplified: string;
  fk_grade: number;
  consistency_score: number;
  audio_seconds: number;
  processing_seconds: number;
}

export function uploadJob(
  file: File,
  onProgress: (pct: number) => void,
): Promise<{ job_id: string }> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    const fd = new FormData();
    fd.append("file", file);
    xhr.open("POST", "/api/jobs");
    xhr.upload.onprogress = (e) => {
      if (e.lengthComputable) onProgress(Math.round((e.loaded / e.total) * 100));
    };
    xhr.onload = () => {
      if (xhr.status === 202) resolve(JSON.parse(xhr.responseText));
      else reject(new Error(safeError(xhr.responseText, xhr.status)));
    };
    xhr.onerror = () => reject(new Error("Network error"));
    xhr.send(fd);
  });
}

export async function getStatus(jobId: string): Promise<JobStatus> {
  const r = await fetch(`/api/jobs/${jobId}`);
  if (!r.ok) throw new Error(safeError(await r.text(), r.status));
  return r.json();
}

export async function getResult(jobId: string): Promise<JobResult> {
  const r = await fetch(`/api/jobs/${jobId}/result`);
  if (!r.ok) throw new Error(safeError(await r.text(), r.status));
  return r.json();
}

export function downloadUrl(jobId: string, fmt: "txt" | "md" | "pdf"): string {
  return `/api/jobs/${jobId}/download?fmt=${fmt}`;
}

function safeError(body: string, status: number): string {
  try {
    const j = JSON.parse(body);
    return j.detail ?? `HTTP ${status}`;
  } catch {
    return `HTTP ${status}`;
  }
}
