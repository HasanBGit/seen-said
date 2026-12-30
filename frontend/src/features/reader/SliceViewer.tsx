import { useEffect, useRef, type Dispatch, type SetStateAction } from "react";
import { WindowToggle, type View } from "./WindowToggle";
import { ZoomControls } from "./ZoomControls";
import { useViewerInput } from "./useViewerInput";
import type { Zoom } from "./zoom";

interface Props {
  images: string[];
  view: View;
  onView: (view: View) => void;
  zoom: Zoom;
  onZoom: Dispatch<SetStateAction<Zoom>>;
}

// Each image holds two panels side by side: the lung window on the left, the soft tissue window on the right.
// The surround is always the darkest surface, in both themes.
export function SliceViewer({ images, view, onView, zoom, onZoom }: Props) {
  const last = images.length - 1;
  const { index, setIndex, frame, handlers } = useViewerInput(last, zoom, onZoom);

  // Fetch and decode every slice ahead, and hold on to them, so scrolling never waits.
  const decoded = useRef<HTMLImageElement[]>([]);
  useEffect(() => {
    decoded.current = images.map((src) => {
      const image = new Image();
      image.src = src;
      void image.decode?.().catch(() => {});
      return image;
    });
  }, [images]);

  if (images.length === 0) {
    return <div className="flex h-full items-center justify-center bg-viewer text-on-viewer-secondary">This scan has no images.</div>;
  }

  const slice = `Slice ${index + 1} of ${images.length}`;
  return (
    <div className="flex h-full min-h-0 flex-col bg-viewer text-on-viewer">
      <div className="relative min-h-0 flex-1">
        <div
          ref={frame}
          role="img"
          aria-label={`${slice}. Drag or use the mouse wheel to scroll. Pinch, double click or press plus and minus to zoom.`}
          {...handlers}
          className={`h-full touch-none select-none overflow-hidden ${zoom.scale > 1 ? "cursor-grab active:cursor-grabbing" : "cursor-ns-resize"}`}
        >
          <div className={`flex h-full w-full items-center justify-center ${zoom.scale > 1 ? "will-change-transform" : ""}`} style={{ transform: `translate(${zoom.x * 100}%, ${zoom.y * 100}%) scale(${zoom.scale})` }}>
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
        </div>
        <span className="pointer-events-none absolute start-2 top-2 rounded-badge bg-viewer px-1 font-mono text-sm tabular-nums text-on-viewer-secondary">
          {index + 1} / {images.length}
        </span>
      </div>
      <div className="flex flex-wrap items-center gap-x-2 px-3 py-1 lg:gap-x-4 lg:px-6 lg:py-3">
        <div className="flex w-full items-center justify-between lg:hidden">
          <ZoomControls zoom={zoom} onZoom={onZoom} tone="viewer" />
          <WindowToggle view={view} onChange={onView} tone="viewer" />
        </div>
        <input
          type="range"
          min={0}
          max={last}
          value={index}
          onChange={(e) => setIndex(Number(e.target.value))}
          aria-label="Slice"
          className="h-11 min-w-full flex-1 accent-signal lg:h-8 lg:min-w-0"
        />
      </div>
    </div>
  );
}
