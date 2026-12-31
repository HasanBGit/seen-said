import { useState } from "react";
import { AnalysisScreen } from "../features/analysis/AnalysisScreen";
import { AssignmentsScreen } from "../features/assignments/AssignmentsScreen";

const pages = { activity: "Activity", assign: "Assign scans" } as const;
type Page = keyof typeof pages;

export function AdminArea() {
  const [page, setPage] = useState<Page>("activity");
  return (
    <div className="flex min-h-full flex-col">
      <nav aria-label="Study pages" className="border-b bg-surface">
        <div className="mx-auto flex max-w-4xl gap-6 px-4 sm:px-8">
          {(Object.keys(pages) as Page[]).map((p) => (
            <button
              key={p}
              type="button"
              aria-current={p === page ? "page" : undefined}
              onClick={() => setPage(p)}
              className={`min-h-11 border-b-2 text-sm font-medium transition-colors duration-150 ${p === page ? "border-ink text-ink" : "border-transparent text-secondary hover:text-ink"}`}
            >
              {pages[p]}
            </button>
          ))}
        </div>
      </nav>
      <div className="flex-1">{page === "activity" ? <AnalysisScreen /> : <AssignmentsScreen />}</div>
    </div>
  );
}
