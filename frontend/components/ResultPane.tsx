"use client";
import { useState } from "react";
import type { JobResult } from "@/lib/api";
import { downloadUrl } from "@/lib/api";

function CopyButton({ text, label }: { text: string; label: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <button
      type="button"
      onClick={async () => {
        await navigator.clipboard.writeText(text);
        setCopied(true);
        setTimeout(() => setCopied(false), 1500);
      }}
      className="text-sm px-3 py-1 rounded-md border border-slate-300 hover:bg-slate-100 focus-visible:ring-2 focus-visible:ring-accent focus-visible:outline-none"
      aria-label={`Copy ${label}`}
    >
      {copied ? "Copied!" : "Copy"}
    </button>
  );
}

export function ResultPane({ result, onReset }: { result: JobResult; onReset: () => void }) {
  return (
    <section className="space-y-6">
      <header className="flex flex-wrap items-center gap-3 justify-between">
        <div className="text-sm text-slate-600">
          Audio {result.audio_seconds.toFixed(1)}s · processed in {result.processing_seconds.toFixed(1)}s ·
          reading grade <strong>{result.fk_grade.toFixed(1)}</strong> ·
          consistency <strong>{result.consistency_score.toFixed(2)}</strong>
        </div>
        <div className="flex flex-wrap gap-2">
          <a className="text-sm px-3 py-1 rounded-md border border-slate-300 hover:bg-slate-100" href={downloadUrl(result.job_id, "txt")}>Download .txt</a>
          <a className="text-sm px-3 py-1 rounded-md border border-slate-300 hover:bg-slate-100" href={downloadUrl(result.job_id, "md")}>Download .md</a>
          <a className="text-sm px-3 py-1 rounded-md border border-slate-300 hover:bg-slate-100" href={downloadUrl(result.job_id, "pdf")}>Download .pdf</a>
          <button type="button" onClick={onReset} className="text-sm px-3 py-1 rounded-md bg-accent text-white hover:opacity-90">
            New upload
          </button>
        </div>
      </header>

      <div className="grid md:grid-cols-2 gap-6">
        <article className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Transcript</h2>
            <CopyButton text={result.transcript} label="transcript" />
          </div>
          <pre className="whitespace-pre-wrap text-sm leading-relaxed font-sans">{result.transcript}</pre>
        </article>

        <article className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Simple Explanation</h2>
            <CopyButton text={result.simplified} label="simple explanation" />
          </div>
          <div className="prose prose-sm max-w-none whitespace-pre-wrap text-sm leading-relaxed">
            {result.simplified}
          </div>
        </article>
      </div>
    </section>
  );
}
