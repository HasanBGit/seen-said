import { useEffect, useRef, useState, type Dispatch, type MouseEvent, type PointerEvent, type SetStateAction } from "react";
import { isModifierHeld, isTypingTarget } from "../../lib/keyboard";
import { ZOOM_STEP } from "./ZoomControls";
import { FIT, panBy, zoomBy, type Point, type Zoom } from "./zoom";

const DRAG_PIXELS_PER_SLICE = 8;
const WHEEL_PIXELS_PER_SLICE = 40;
const DOUBLE_CLICK_ZOOM = 2.5;

// Where a pointer is in the viewer, as a share of its size from the middle.
function pointIn(node: Element, clientX: number, clientY: number): Point {
  const box = node.getBoundingClientRect();
  return { x: (clientX - box.left) / box.width - 0.5, y: (clientY - box.top) / box.height - 0.5 };
}

const clamp = (n: number, last: number) => Math.min(last, Math.max(0, n));

// Which slice is shown and how the scan is zoomed, driven by the wheel, the keys, the mouse and touch.
export function useViewerInput(last: number, zoom: Zoom, onZoom: Dispatch<SetStateAction<Zoom>>) {
  const [index, setIndex] = useState(0);
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const drag = useRef<{ y: number; start: number } | null>(null);
  const frame = useRef<HTMLDivElement>(null);
  // The wheel scrolls slices. With Ctrl or Command, which is also what a trackpad pinch sends, it zooms.
  useEffect(() => {
    const node = frame.current;
    if (!node) return;
    let travelled = 0;
    const onWheel = (event: WheelEvent) => {
      event.preventDefault();
      const pixels = event.deltaMode === 1 ? event.deltaY * WHEEL_PIXELS_PER_SLICE : event.deltaY;
      if (event.ctrlKey || event.metaKey) {
        const at = pointIn(node, event.clientX, event.clientY);
        onZoom((z) => zoomBy(z, Math.exp(-Math.max(-25, Math.min(25, pixels)) / 100), at));
        return;
      }
      // One notch of a mouse wheel is one slice. A trackpad adds up small moves.
      travelled += Math.max(-WHEEL_PIXELS_PER_SLICE, Math.min(WHEEL_PIXELS_PER_SLICE, pixels));
      const slices = Math.trunc(travelled / WHEEL_PIXELS_PER_SLICE);
      travelled -= slices * WHEEL_PIXELS_PER_SLICE;
      if (slices) setIndex((i) => clamp(i + slices, last));
    };
    node.addEventListener("wheel", onWheel, { passive: false });
    return () => node.removeEventListener("wheel", onWheel);
  }, [last, onZoom]);

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (isModifierHeld(event) || isTypingTarget(event.target)) return;
      if (event.target instanceof HTMLInputElement && event.target.type === "range") return;
      const zooms: Record<string, (z: Zoom) => Zoom> = {
        "+": (z) => zoomBy(z, ZOOM_STEP),
        "=": (z) => zoomBy(z, ZOOM_STEP),
        "-": (z) => zoomBy(z, 1 / ZOOM_STEP),
        "0": () => FIT,
      };
      const steps: Record<string, (i: number) => number> = {
        ArrowDown: (i) => i + 1,
        ArrowUp: (i) => i - 1,
        PageDown: (i) => i + 10,
        PageUp: (i) => i - 10,
        Home: () => 0,
        End: () => last,
      };
      const zooming = zooms[event.key];
      const step = steps[event.key];
      if (zooming) onZoom(zooming);
      else if (step) setIndex((i) => clamp(step(i), last));
      else return;
      event.preventDefault();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [last, onZoom]);

  // One pointer scrolls slices, or moves the image when zoomed. Two pointers pinch.
  const onPointerDown = (e: PointerEvent<HTMLDivElement>) => {
    e.currentTarget.setPointerCapture(e.pointerId);
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag.current = pointers.current.size === 1 ? { y: e.clientY, start: index } : null;
  };

  const onPointerMove = (e: PointerEvent<HTMLDivElement>) => {
    const before = pointers.current.get(e.pointerId);
    if (!before) return;
    const now = { x: e.clientX, y: e.clientY };
    pointers.current.set(e.pointerId, now);
    const node = e.currentTarget;
    const { width, height } = node.getBoundingClientRect();
    const other = [...pointers.current].find(([id]) => id !== e.pointerId)?.[1];
    if (other) {
      const factor = Math.hypot(now.x - other.x, now.y - other.y) / (Math.hypot(before.x - other.x, before.y - other.y) || 1);
      const at = pointIn(node, (now.x + other.x) / 2, (now.y + other.y) / 2);
      onZoom((z) => panBy(zoomBy(z, factor, at), (now.x - before.x) / 2 / width, (now.y - before.y) / 2 / height));
    } else if (zoom.scale > 1) {
      onZoom((z) => panBy(z, (now.x - before.x) / width, (now.y - before.y) / height));
    } else if (drag.current) {
      setIndex(clamp(drag.current.start + Math.round((now.y - drag.current.y) / DRAG_PIXELS_PER_SLICE), last));
    }
  };

  const onPointerEnd = (e: PointerEvent<HTMLDivElement>) => {
    pointers.current.delete(e.pointerId);
    drag.current = null;
  };

  const onDoubleClick = (e: MouseEvent<HTMLDivElement>) => {
    const at = pointIn(e.currentTarget, e.clientX, e.clientY);
    onZoom((z) => (z.scale > 1 ? FIT : zoomBy(z, DOUBLE_CLICK_ZOOM, at)));
  };

  return { index, setIndex, frame, handlers: { onPointerDown, onPointerMove, onPointerUp: onPointerEnd, onPointerCancel: onPointerEnd, onDoubleClick } };
}
