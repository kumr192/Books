"use client";
import { useEffect, useRef, useState } from "react";
import { Dropzone } from "@/components/Dropzone";
import { JobProgress } from "@/components/JobProgress";
import { ResultPane } from "@/components/ResultPane";
import { getResult, getStatus, uploadJob } from "@/lib/api";
import type { JobResult, JobStatus } from "@/lib/api";

type UiState = "idle" | "uploading" | "queued" | "processing" | "done" | "error";

const MAX_MB = 200;

export default function Page() {
  const [uiState, setUiState] = useState<UiState>("idle");
  const [uploadPct, setUploadPct] = useState(0);
  const [status, setStatus] = useState<JobStatus | null>(null);
  const [result, setResult] = useState<JobResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pollRef = useRef<number | null>(null);

  useEffect(() => () => {
    if (pollRef.current) window.clearTimeout(pollRef.current);
  }, []);

  function reset() {
    if (pollRef.current) window.clearTimeout(pollRef.current);
    setUiState("idle");
    setUploadPct(0);
    setStatus(null);
    setResult(null);
    setError(null);
  }

  async function handleFile(file: File) {
    reset();
    setUiState("uploading");
    try {
      const { job_id } = await uploadJob(file, setUploadPct);
      setUiState("queued");
      pollUntilDone(job_id);
    } catch (e) {
      setError((e as Error).message);
      setUiState("error");
    }
  }

  function pollUntilDone(jobId: string) {
    const tick = async () => {
      try {
        const s = await getStatus(jobId);
        setStatus(s);
        if (s.state === "done") {
          const r = await getResult(jobId);
          setResult(r);
          setUiState("done");
          return;
        }
        if (s.state === "error") {
          setError(s.message || "Processing failed");
          setUiState("error");
          return;
        }
        setUiState(s.state);
        pollRef.current = window.setTimeout(tick, 2000);
      } catch (e) {
        setError((e as Error).message);
        setUiState("error");
      }
    };
    tick();
  }

  return (
    <main className="max-w-5xl mx-auto px-4 py-12 space-y-8">
      <header className="space-y-2">
        <h1 className="text-3xl font-bold">ClearCast</h1>
        <p className="text-slate-600">
          Upload an M4A. Get an accurate transcript and a 5th-grade-friendly explanation.
        </p>
      </header>

      {uiState === "idle" && <Dropzone onFile={handleFile} maxMb={MAX_MB} />}

      {(uiState === "uploading" || uiState === "queued" || uiState === "processing") && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6">
          <JobProgress
            stage={status?.stage ?? "queued"}
            progress={status?.progress ?? 0}
            uploadPct={uploadPct}
            state={uiState}
          />
        </div>
      )}

      {uiState === "error" && (
        <div role="alert" className="bg-red-50 border border-red-200 text-red-900 rounded-xl p-4 space-y-3">
          <p className="font-medium">Something went wrong</p>
          <p className="text-sm">{error}</p>
          <button type="button" onClick={reset} className="text-sm px-3 py-1 rounded-md bg-red-600 text-white">
            Try again
          </button>
        </div>
      )}

      {uiState === "done" && result && <ResultPane result={result} onReset={reset} />}
    </main>
  );
}
