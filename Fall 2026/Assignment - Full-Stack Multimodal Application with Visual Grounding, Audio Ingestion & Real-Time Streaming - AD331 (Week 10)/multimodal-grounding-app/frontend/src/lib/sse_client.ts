export type GroundedBox = {
  type: "box";
  label: string;
  box_2d: [number, number, number, number];
  severity: "LOW" | "MED" | "HIGH";
};

export type StreamEvent =
  | { type: "status"; message: string }
  | { type: "transcription"; text: string }
  | { type: "text"; delta: string }
  | GroundedBox;

export async function transcribeAudio(blob: Blob): Promise<string> {
  const formData = new FormData();
  formData.append("audio", blob, "audio.webm");
  const response = await fetch(
    `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/transcribe`,
    { method: "POST", body: formData },
  );
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Transcription failed with status ${response.status}`);
  }
  const result = (await response.json()) as { text: string };
  return result.text;
}

export async function streamAnalysis(
  formData: FormData,
  onEvent: (event: StreamEvent) => void,
): Promise<void> {
  const response = await fetch(
    `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/analyze`,
    { method: "POST", body: formData },
  );

  if (!response.ok || !response.body) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with status ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  const emitRecord = (record: string) => {
    const data = record
      .split(/\r?\n/)
      .find((line) => line.startsWith("data:"))
      ?.slice(5)
      .trim();
    if (data) onEvent(JSON.parse(data) as StreamEvent);
  };

  while (true) {
    const { value, done } = await reader.read();
    buffer += decoder.decode(value ?? new Uint8Array(), { stream: !done });
    const records = buffer.split(/\r?\n\r?\n/);
    buffer = records.pop() ?? "";
    records.forEach(emitRecord);
    if (done) {
      if (buffer.trim()) emitRecord(buffer);
      break;
    }
  }
}

