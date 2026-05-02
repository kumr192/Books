"use client";
import { useDropzone } from "react-dropzone";

interface Props {
  onFile: (file: File) => void;
  maxMb: number;
}

export function Dropzone({ onFile, maxMb }: Props) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    multiple: false,
    accept: { "audio/mp4": [".m4a", ".m4b"], "video/mp4": [".mp4"] },
    maxSize: maxMb * 1024 * 1024,
    onDrop: (accepted) => {
      if (accepted[0]) onFile(accepted[0]);
    },
  });

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-2xl p-12 text-center cursor-pointer transition-colors focus-visible:ring-2 focus-visible:ring-accent focus-visible:outline-none ${
        isDragActive ? "border-accent bg-blue-50" : "border-slate-300 hover:border-accent"
      }`}
      role="button"
      tabIndex={0}
      aria-label="Upload an M4A audio file"
    >
      <input {...getInputProps()} />
      <p className="text-lg font-medium">
        {isDragActive ? "Drop the file here" : "Drag & drop an M4A file, or click to browse"}
      </p>
      <p className="text-sm text-slate-500 mt-2">Up to {maxMb} MB / 2 hours.</p>
    </div>
  );
}
