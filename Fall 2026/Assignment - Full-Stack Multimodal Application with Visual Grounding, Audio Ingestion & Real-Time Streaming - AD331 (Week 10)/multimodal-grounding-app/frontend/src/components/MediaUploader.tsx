"use client";

import { Mic, Square, Upload } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { transcribeAudio } from "../lib/sse_client";

type MediaUploaderProps = {
  imageFile: File | null;
  audioBlob: Blob | null;
  query: string;
  busy: boolean;
  onImage: (file: File | null) => void;
  onAudio: (blob: Blob | null) => void;
  onVoiceTranscription: (text: string) => void;
  onQuery: (value: string) => void;
  onSubmit: () => void;
};

export function MediaUploader({ imageFile, audioBlob, query, busy, onImage, onAudio, onVoiceTranscription, onQuery, onSubmit }: MediaUploaderProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const recorderRef = useRef<MediaRecorder | null>(null);
  const [recording, setRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const [transcribing, setTranscribing] = useState(false);

  useEffect(() => {
    if (!recording) return;
    const timer = window.setInterval(() => setRecordingSeconds((seconds) => seconds + 1), 1000);
    return () => window.clearInterval(timer);
  }, [recording]);

  function acceptImage(file: File | undefined) {
    if (file && file.type.startsWith("image/")) onImage(file);
  }

  async function toggleRecording() {
    if (recording) {
      recorderRef.current?.stop();
      setRecording(false);
      setRecordingSeconds(0);
      return;
    }
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      return;
    }
    const recorder = new MediaRecorder(stream);
    const chunks: Blob[] = [];
    recorder.ondataavailable = (event) => chunks.push(event.data);
    recorder.onstop = async () => {
      const blob = new Blob(chunks, { type: recorder.mimeType || "audio/webm" });
      onAudio(blob);
      stream.getTracks().forEach((track) => track.stop());
      setTranscribing(true);
      try {
        const transcript = await transcribeAudio(blob);
        onVoiceTranscription(transcript);
      } catch {
        onVoiceTranscription("");
      } finally {
        setTranscribing(false);
      }
    };
    recorder.start();
    recorderRef.current = recorder;
    setRecording(true);
    setRecordingSeconds(0);
  }

  return (
    <section className="rounded-3xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-600">Input tray</p>
          <h2 className="mt-1 text-xl font-semibold text-slate-950">Add an inspection request</h2>
        </div>
        <Upload className="text-cyan-600" size={22} />
      </div>

      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        onDragOver={(event) => { event.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={(event) => { event.preventDefault(); setIsDragging(false); acceptImage(event.dataTransfer.files[0]); }}
        className={`mt-5 flex min-h-28 w-full flex-col items-center justify-center rounded-2xl border-2 border-dashed px-4 text-sm transition ${isDragging ? "border-cyan-500 bg-cyan-50 text-cyan-800" : "border-slate-300 bg-slate-50 text-slate-600 hover:border-cyan-500 hover:bg-cyan-50"}`}
      >
        <span className="font-medium">{imageFile?.name ?? "Choose a PNG, JPEG, or WebP image"}</span>
        <span className="mt-1 text-xs">Drop an image here or click to browse.</span>
      </button>
      <input ref={inputRef} type="file" accept="image/png,image/jpeg,image/webp" className="hidden" onChange={(event) => acceptImage(event.target.files?.[0])} />

      <div className="mt-4 flex gap-3">
        <button type="button" onClick={toggleRecording} className={`flex flex-1 items-center justify-center gap-2 rounded-xl px-4 py-3 text-sm font-semibold ${recording ? "bg-rose-100 text-rose-700" : "bg-slate-100 text-slate-700"}`}>
          {recording ? <Square size={16} /> : <Mic size={16} />}
          {recording ? `Stop recording · 0:${String(recordingSeconds).padStart(2, "0")}` : audioBlob ? "Record again" : "Record voice query"}
        </button>
        <span className="flex items-center rounded-xl bg-slate-50 px-3 text-xs text-slate-500">{transcribing ? "Transcribing..." : audioBlob ? "Audio ready" : "Optional"}</span>
      </div>
      {recording && <div className="mt-3 flex items-center justify-center gap-1" aria-label="Recording in progress">
        {[0, 1, 2, 3, 4, 5, 6].map((bar) => <span key={bar} className="h-5 w-1 rounded-full bg-rose-400 animate-pulse" style={{ animationDelay: `${bar * 80}ms` }} />)}
      </div>}

      <label className="mt-4 block text-sm font-medium text-slate-700" htmlFor="query">
        Text query
        <textarea id="query" value={query} onChange={(event) => onQuery(event.target.value)} placeholder="Highlight a region or describe what to inspect..." className="mt-2 min-h-24 w-full resize-y rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm outline-none ring-cyan-500 transition focus:ring-2" />
      </label>

      <button type="button" disabled={busy || !imageFile} onClick={onSubmit} className="mt-4 w-full rounded-xl bg-slate-950 px-4 py-3 text-sm font-semibold text-white transition hover:bg-cyan-700 disabled:cursor-not-allowed disabled:opacity-40">
        {busy ? "Analyzing..." : "Start multimodal analysis"}
      </button>
    </section>
  );
}

