// Zoom and pan of the scan. x and y are the pan as a share of the viewer's width and height, so no pixel sizes are needed.
export interface Zoom {
  scale: number;
  x: number;
  y: number;
}
// A point in the viewer, as a share of its size, with 0,0 in the middle.
export interface Point {
  x: number;
  y: number;
}

export const FIT: Zoom = { scale: 1, x: 0, y: 0 };
export const MAX_ZOOM = 10;

const within = (value: number, min: number, max: number) => Math.min(max, Math.max(min, value));

// The pan is held inside the image, so it can never be dragged out of sight.
function place(scale: number, x: number, y: number): Zoom {
  const limit = (scale - 1) / 2;
  return { scale, x: within(x, -limit, limit) || 0, y: within(y, -limit, limit) || 0 };
}

// Zooms so that whatever is under `at` stays under it.
export function zoomBy(zoom: Zoom, factor: number, at: Point = { x: 0, y: 0 }): Zoom {
  const next = within(zoom.scale * factor, 1, MAX_ZOOM);
  const scale = next < 1.001 ? 1 : next;
  const ratio = scale / zoom.scale;
  return place(scale, at.x - (at.x - zoom.x) * ratio, at.y - (at.y - zoom.y) * ratio);
}

export function panBy(zoom: Zoom, dx: number, dy: number): Zoom {
  return place(zoom.scale, zoom.x + dx, zoom.y + dy);
}
