import { describe, expect, it } from "vitest";
import { FIT, MAX_ZOOM, panBy, zoomBy } from "./zoom";

describe("zoom", () => {
  it("never goes below the fitted image or above the maximum", () => {
    expect(zoomBy(FIT, 0.1)).toEqual(FIT);
    expect(zoomBy(FIT, 1000).scale).toBe(MAX_ZOOM);
  });

  it("keeps the point under the pointer where it is", () => {
    const at = { x: 0.25, y: -0.1 };
    const zoomed = zoomBy(FIT, 2, at);
    expect((at.x - zoomed.x) / zoomed.scale).toBeCloseTo(at.x);
    expect((at.y - zoomed.y) / zoomed.scale).toBeCloseTo(at.y);
  });

  it("does not let the image be dragged out of sight", () => {
    expect(panBy(FIT, 0.4, 0.4)).toEqual(FIT);
    expect(panBy(zoomBy(FIT, 3), 5, -5)).toEqual({ scale: 3, x: 1, y: -1 });
  });

  it("returns to the centre when zoomed all the way out", () => {
    expect(zoomBy(panBy(zoomBy(FIT, 4), 1, 1), 0.25)).toEqual(FIT);
  });
});
