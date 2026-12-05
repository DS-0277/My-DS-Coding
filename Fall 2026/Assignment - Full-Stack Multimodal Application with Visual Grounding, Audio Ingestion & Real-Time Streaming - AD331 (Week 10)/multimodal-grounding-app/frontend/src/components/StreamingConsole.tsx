type StreamingConsoleProps = { text: string; transcription: string; status: string; error: string | null; metrics: { transcriptionMs: number | null; ttftMs: number | null; totalMs: number | null } };

export function StreamingConsole({ text, transcription, status, error, metrics }: StreamingConsoleProps) {
  const lines = text.split("\n");
  return (
    <section className="rounded-3xl border border-slate-800 bg-slate-950 p-5 text-slate-100 shadow-xl">
      <div className="flex items-center justify-between">
        <div><p className="text-xs font-semibold uppercase tracking-[0.2em] text-cyan-300">Live stream</p><h2 className="mt-1 text-xl font-semibold">Analysis console</h2></div>
        <span className="rounded-full bg-cyan-400/10 px-3 py-1 text-xs text-cyan-200">{status}</span>
      </div>
      {transcription && <div className="mt-5 rounded-2xl bg-white/5 p-3 text-sm text-slate-300"><span className="font-semibold text-cyan-200">Transcription: </span>{transcription}</div>}
      <div className="mt-4 min-h-48 rounded-2xl bg-black/20 p-4 text-sm leading-7 text-slate-200" aria-live="polite">
        {text ? lines.map((line, index) => <p key={`${index}-${line}`} className={line.startsWith("#") ? "font-semibold text-white" : line.startsWith("-") ? "pl-3" : ""}>{line.replace(/^#+\s*/, "").replace(/^[-]\s*/, "• ") || "\u00a0"}</p>) : <p>Streamed model output will appear here.</p>}
      </div>
      <div className="mt-4 grid grid-cols-3 gap-2 text-xs text-slate-400">
        <div className="rounded-xl bg-white/5 p-3"><span className="block text-slate-500">Transcription</span><strong className="text-slate-200">{metrics.transcriptionMs == null ? "—" : `${metrics.transcriptionMs} ms`}</strong></div>
        <div className="rounded-xl bg-white/5 p-3"><span className="block text-slate-500">First token</span><strong className="text-slate-200">{metrics.ttftMs == null ? "—" : `${metrics.ttftMs} ms`}</strong></div>
        <div className="rounded-xl bg-white/5 p-3"><span className="block text-slate-500">Total</span><strong className="text-slate-200">{metrics.totalMs == null ? "—" : `${metrics.totalMs} ms`}</strong></div>
      </div>
      {error && <p className="mt-3 rounded-xl bg-rose-400/10 p-3 text-sm text-rose-200">{error}</p>}
    </section>
  );
}

