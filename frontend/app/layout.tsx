import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ClearCast",
  description: "Upload an M4A audio file, get a transcript and a kid-friendly explanation.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
