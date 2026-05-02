"use client";
import type { Stage } from "@/lib/api";

const STAGE_LABEL: Record<Stage, string> = {
  queued: "Queued",
  normalizing: "Preparing audio",
  transcribing: "Transcribing",
  simplifying: "Writing the simple version",
  verifying: "Checking facts",
  done: "Done",
};

export function JobProgress({
  stage,
  progress,
  uploadPct,
  state,
}: {
  stage: Stage;
  progress: number;
  uploadPct: number;
  state: "uploading" | "queued" | "processing" | "done" | "error";
}) {
  const label = state === "uploading" ? "Uploading" : STAGE_LABEL[stage];
  const pct = state === "uploading" ? uploadPct : progress;

  return (
    <div aria-live="polite" className="space-y-3">
      <div className="flex items-baseline justify-between">
        <span className="font-medium">{label}</span>
        <span className="text-sm text-slate-500">{pct}%</span>
      </div>
      <div className="h-2 rounded-full bg-slate-200 overflow-hidden" role="progressbar" aria-valuenow={pct} aria-valuemin={0} aria-valuemax={100}>
        <div className="h-full bg-accent transition-all" style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}
