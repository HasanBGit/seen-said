import type { ReactNode } from "react";

// One place for the loading, empty and error states, so every screen words them the same way.
export function StateMessage({ kind, title, children }: { kind: "loading" | "empty" | "error"; title: string; children?: ReactNode }) {
  return (
    <div role={kind === "error" ? "alert" : "status"} className="mx-auto max-w-md px-6 py-16 text-center">
      <p className={`text-lg font-medium ${kind === "error" ? "text-danger" : "text-ink"}`}>{title}</p>
      {children && <div className="mt-2 text-sm text-secondary">{children}</div>}
    </div>
  );
}
