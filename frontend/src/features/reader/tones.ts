// The viewer controls sit in the side panel on a wide screen and on the dark viewer on a small one.
export const TONES = {
  panel: { gap: "gap-2", on: "border-signal bg-raised text-ink", off: "text-secondary hover:bg-raised hover:text-ink" },
  viewer: { gap: "gap-1", on: "border-transparent bg-on-viewer text-viewer", off: "border-transparent text-on-viewer-secondary hover:text-on-viewer" },
};
export type Tone = keyof typeof TONES;
