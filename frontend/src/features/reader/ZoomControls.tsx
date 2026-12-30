import type { Dispatch, SetStateAction } from "react";
import { TONES, type Tone } from "./tones";
import { FIT, MAX_ZOOM, zoomBy, type Zoom } from "./zoom";

export const ZOOM_STEP = 1.5;

export function ZoomControls({ zoom, onZoom, tone = "panel" }: { zoom: Zoom; onZoom: Dispatch<SetStateAction<Zoom>>; tone?: Tone }) {
  const button = `min-h-11 min-w-11 rounded-control border text-sm tabular-nums transition-colors duration-150 disabled:opacity-40 ${TONES[tone].off} ${
    tone === "panel" ? "flex-1" : ""
  }`;
  return (
    <div role="group" aria-label="Zoom" className={`flex ${TONES[tone].gap}`}>
      <button type="button" aria-label="Zoom out" disabled={zoom.scale === 1} onClick={() => onZoom((z) => zoomBy(z, 1 / ZOOM_STEP))} className={`${button} text-lg`}>
        −
      </button>
      <button type="button" aria-label="Reset zoom" onClick={() => onZoom(FIT)} className={button}>
        {Math.round(zoom.scale * 10) / 10}×
      </button>
      <button type="button" aria-label="Zoom in" disabled={zoom.scale === MAX_ZOOM} onClick={() => onZoom((z) => zoomBy(z, ZOOM_STEP))} className={`${button} text-lg`}>
        +
      </button>
    </div>
  );
}
