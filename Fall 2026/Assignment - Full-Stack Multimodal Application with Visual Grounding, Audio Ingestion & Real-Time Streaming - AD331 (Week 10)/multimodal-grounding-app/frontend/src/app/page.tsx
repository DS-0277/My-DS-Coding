"use client";

import { useMemo, useRef, useState } from "react";

import { GroundingCanvas } from "../components/GroundingCanvas";
import { MediaUploader } from "../components/MediaUploader";
import { StreamingConsole } from "../components/StreamingConsole";
import { streamAnalysis, type GroundedBox, type StreamEvent } from "../lib/sse_client";

export default function Home() {
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [query, setQuery] = useState("");
  const [text, setText] = useState("");
  const [transcription, setTranscription] = useState("");
  const [status, setStatus] = useState("Ready");
  const [error, setError] = useState<string | null>(null);
  const [boxes, setBoxes] = useState<GroundedBox[]>([]);
  const [showBoxes, setShowBoxes] = useState(true);
  const [busy, setBusy] = useState(false);
  const [metrics, setMetrics] = useState({ transcriptionMs: null as number | null, ttftMs: null as number | null, totalMs: null as number | null });
  const startedAt = useRef<number | null>(null);
  const transcriptionAt = useRef<number | null>(null);
  const firstTokenAt = useRef<number | null>(null);

  const imageUrl = useMemo(() => (imageFile ? URL.createObjectURL(imageFile) : null), [imageFile]);

  async function runAnalysis() {
    if (!imageFile) return;
    setBusy(true);
    setText("");
    setTranscription("");
    setBoxes([]);
    setError(null);
    setStatus("Connecting");
    startedAt.current = performance.now();
    transcriptionAt.current = null;
    firstTokenAt.current = null;
    setMetrics({ transcriptionMs: null, ttftMs: null, totalMs: null });

    const formData = new FormData();
    formData.append("image", imageFile);
    formData.append("query", query);
    if (audioBlob) formData.append("audio", audioBlob, "audio.webm");

    try {
      await streamAnalysis(formData, (event: StreamEvent) => {
        if (event.type === "text") {
          if (firstTokenAt.current == null) {
            firstTokenAt.current = performance.now();
            setMetrics((current) => ({ ...current, ttftMs: Math.round(firstTokenAt.current! - (startedAt.current ?? firstTokenAt.current!)) }));
          }
          setText((current) => current + event.delta);
          setStatus("Streaming");
        } else if (event.type === "box") {
          setBoxes((current) => [...current, event]);
        } else if (event.type === "transcription") {
          transcriptionAt.current = performance.now();
          setMetrics((current) => ({ ...current, transcriptionMs: Math.round(transcriptionAt.current! - (startedAt.current ?? transcriptionAt.current!)) }));
          setTranscription(event.text);
        } else if (event.type === "status") {
          setStatus(event.message);
        }
      });
      setStatus("Complete");
      setMetrics((current) => ({ ...current, totalMs: Math.round(performance.now() - (startedAt.current ?? performance.now())) }));
    } catch (caught) {
      setStatus("Error");
      setError(caught instanceof Error ? caught.message : "The analysis failed.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f4f7fb] text-slate-950">
      <div className="mx-auto max-w-7xl px-5 py-10 sm:px-8 lg:py-14">
        <header className="max-w-3xl">
          <p className="text-xs font-semibold uppercase tracking-[0.25em] text-cyan-700">Multimodal field intelligence</p>
          <h1 className="mt-3 text-4xl font-semibold tracking-tight sm:text-6xl">Ground every finding in the image.</h1>
          <p className="mt-5 text-lg leading-8 text-slate-600">Upload a scene, ask a question by voice or text, and watch the first visual-grounding draft stream into place.</p>
        </header>

        <div className="mt-10 grid gap-6 lg:grid-cols-[0.82fr_1.18fr]">
          <MediaUploader imageFile={imageFile} audioBlob={audioBlob} query={query} busy={busy} onImage={setImageFile} onAudio={setAudioBlob} onVoiceTranscription={(transcript) => { if (transcript) setQuery((current) => current ? `${current}\n${transcript}` : transcript); }} onQuery={setQuery} onSubmit={runAnalysis} />
          <div>
            <GroundingCanvas imageUrl={imageUrl} boxes={boxes} showBoxes={showBoxes} />
            <div className="mt-4 flex items-center justify-between rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm">
              <span className="text-slate-600">{boxes.length} grounded regions received</span>
              <label className="flex items-center gap-2 text-slate-700"><input type="checkbox" checked={showBoxes} onChange={(event) => setShowBoxes(event.target.checked)} /> Show boxes</label>
            </div>
          </div>
        </div>

        <div className="mt-6"><StreamingConsole text={text} transcription={transcription} status={status} error={error} metrics={metrics} /></div>
      </div>
    </main>
  );
}

