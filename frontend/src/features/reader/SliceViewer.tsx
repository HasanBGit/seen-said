import { useEffect, useRef, useState } from "react";
import { Key } from "../../components/Key";
import { isModifierHeld, isTypingTarget } from "../../lib/keyboard";

type View = "lung" | "soft" | "both";
const VIEWS: { value: View; label: string }[] = [
  { value: "lung", label: "Lung" },
  { value: "soft", label: "Soft tissue" },
  { value: "both", label: "Both" },
];
const DRAG_PIXELS_PER_SLICE = 8;

// Each image holds two panels side by side: the lung window on the left, the soft tissue window on the right.
// The surround is always the darkest surface, in both themes.
export function SliceViewer({ images }: { images: string[] }) {
  const [index, setIndex] = useState(0);
  const [view, setView] = useState<View>(() => (window.matchMedia("(min-width: 640px)").matches ? "both" : "lung"));
  const drag = useRef<{ y: number; start: number } | null>(null);
  const frame = useRef<HTMLDivElement>(null);
  const last = images.length - 1;
  const clamp = (n: number) => Math.min(last, Math.max(0, n));

  useEffect(() => {
    const node = frame.current;
    if (!node) return;
    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      setIndex((i) => clamp(i + Math.sign(event.deltaY)));
    };
    node.addEventListener("wheel", onWheel, { passive: false });
    return () => node.removeEventListener("wheel", onWheel);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [last]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (isModifierHeld(event) || isTypingTarget(event.target)) return;
      if (event.target instanceof HTMLInputElement && event.target.type === "range") return;
      const steps: Record<string, (i: number) => number> = {
        ArrowDown: (i) => i + 1,
        ArrowUp: (i) => i - 1,
        PageDown: (i) => i + 10,
        PageUp: (i) => i - 10,
        Home: () => 0,
        End: () => last,
      };
      const step = steps[event.key];
      if (!step) return;
      event.preventDefault();
      setIndex((i) => clamp(step(i)));
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [last]);

  useEffect(() => {
    images.forEach((src) => {
      new Image().src = src;
    });
  }, [images]);

  if (images.length === 0) {
    return <div className="flex h-full items-center justify-center bg-viewer text-on-viewer-secondary">This scan has no images.</div>;
  }

  const slice = `Slice ${index + 1} of ${images.length}`;
  return (
    <div className="flex h-full min-h-0 flex-col bg-viewer text-on-viewer">
      <div
        ref={frame}
        role="img"
        aria-label={`${slice}. Drag, use the mouse wheel or the up and down keys to scroll.`}
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          drag.current = { y: e.clientY, start: index };
        }}
        onPointerMove={(e) => {
          if (drag.current) setIndex(clamp(drag.current.start + Math.round((e.clientY - drag.current.y) / DRAG_PIXELS_PER_SLICE)));
        }}
        onPointerUp={() => (drag.current = null)}
        onPointerCancel={() => (drag.current = null)}
        className="flex min-h-0 flex-1 cursor-ns-resize touch-none select-none items-center justify-center"
      >
        {view === "both" ? (
          <img src={images[index]} alt="" className="h-full w-full object-contain" draggable={false} />
        ) : (
          <div className="aspect-square h-full max-w-full">
            <img
              src={images[index]}
              alt=""
              className={`h-full w-full object-cover ${view === "lung" ? "object-left" : "object-right"}`}
              draggable={false}
            />
          </div>
        )}
      </div>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 px-4 py-3 sm:px-6">
        <span className="w-20 font-mono text-sm tabular-nums text-on-viewer-secondary">
          {index + 1} / {images.length}
        </span>
        <input
          type="range"
          min={0}
          max={last}
          value={index}
          onChange={(e) => setIndex(Number(e.target.value))}
          aria-label="Slice"
          className="order-last h-8 min-w-full flex-1 accent-signal sm:order-none sm:min-w-0"
        />
        <div role="group" aria-label="Window" className="flex gap-1">
          {VIEWS.map((v) => (
            <button
              key={v.value}
              type="button"
              aria-pressed={view === v.value}
              onClick={() => setView(v.value)}
              className={`min-h-9 rounded-control px-3 text-sm ${v.value === "both" ? "hidden sm:block" : ""} ${
                view === v.value ? "bg-on-viewer text-viewer" : "text-on-viewer-secondary hover:text-on-viewer"
              }`}
            >
              {v.label}
            </button>
          ))}
        </div>
        <span className="hidden items-center gap-1 text-xs text-on-viewer-secondary lg:flex">
          <Key>↑</Key>
          <Key>↓</Key> scroll
        </span>
      </div>
    </div>
  );
}
