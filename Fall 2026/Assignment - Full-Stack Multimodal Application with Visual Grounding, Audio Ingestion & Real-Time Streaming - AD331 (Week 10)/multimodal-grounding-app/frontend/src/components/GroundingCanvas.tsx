"use client";

import type { GroundedBox } from "../lib/sse_client";
import { useEffect, useRef, useState } from "react";

type GroundingCanvasProps = { imageUrl: string | null; boxes: GroundedBox[]; showBoxes: boolean };
const severityColor = { LOW: "#22c55e", MED: "#f59e0b", HIGH: "#ef4444" };

export function GroundingCanvas({ imageUrl, boxes, showBoxes }: GroundingCanvasProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const [imageBounds, setImageBounds] = useState({ left: 0, top: 0, width: 0, height: 0 });
  const [hoveredBox, setHoveredBox] = useState<GroundedBox | null>(null);

  useEffect(() => {
    const measureImage = () => {
      const container = containerRef.current?.getBoundingClientRect();
      const image = imageRef.current?.getBoundingClientRect();
      if (!container || !image) return;
      setImageBounds({
        left: image.left - container.left,
        top: image.top - container.top,
        width: image.width,
        height: image.height,
      });
    };

    measureImage();
    const observer = new ResizeObserver(measureImage);
    if (containerRef.current) observer.observe(containerRef.current);
    if (imageRef.current) observer.observe(imageRef.current);
    return () => observer.disconnect();
  }, [imageUrl]);

  if (!imageUrl) return <div className="flex min-h-[420px] items-center justify-center rounded-3xl border border-dashed border-slate-300 bg-slate-100 text-sm text-slate-500">Your uploaded image will appear here.</div>;

  return (
    <div ref={containerRef} className="relative overflow-hidden rounded-3xl bg-slate-950 shadow-xl">
      <img ref={imageRef} src={imageUrl} alt="Uploaded inspection" className="block max-h-[620px] w-full object-contain" onLoad={() => {
        const image = imageRef.current;
        const container = containerRef.current;
        if (!image || !container) return;
        const imageRect = image.getBoundingClientRect();
        const containerRect = container.getBoundingClientRect();
        setImageBounds({ left: imageRect.left - containerRect.left, top: imageRect.top - containerRect.top, width: imageRect.width, height: imageRect.height });
      }} />
      {showBoxes && imageBounds.width > 0 && <svg className="pointer-events-none absolute" style={imageBounds} viewBox="0 0 1000 1000" preserveAspectRatio="none" role="img" aria-label="Visual grounding annotations">
        {boxes.map((box) => {
          const [ymin, xmin, ymax, xmax] = box.box_2d;
          return <g key={`${box.label}-${box.box_2d.join("-")}`} onMouseEnter={() => setHoveredBox(box)} onMouseLeave={() => setHoveredBox(null)} className="pointer-events-auto">
            <rect x={xmin} y={ymin} width={xmax - xmin} height={ymax - ymin} fill="transparent" stroke={severityColor[box.severity]} strokeWidth="6" className="animate-[grounding-in_300ms_ease-out]" />
            <text x={xmin + 8} y={Math.max(24, ymin + 24)} fill="white" fontSize="22" fontWeight="700">{box.label} · {box.severity}</text>
          </g>;
        })}
      </svg>}
      {hoveredBox && imageBounds.width > 0 && <div className="pointer-events-none absolute z-10 max-w-56 rounded-xl bg-slate-950/95 px-3 py-2 text-xs text-white shadow-lg" style={{ left: imageBounds.left + (hoveredBox.box_2d[1] / 1000) * imageBounds.width, top: imageBounds.top + (hoveredBox.box_2d[0] / 1000) * imageBounds.height - 12 }}>
        <p className="font-semibold">{hoveredBox.label}</p>
        <p className="mt-1 text-slate-300">Severity: {hoveredBox.severity}</p>
        <p className="text-slate-400">Coordinates: {hoveredBox.box_2d.join(", ")}</p>
      </div>}
    </div>
  );
}

