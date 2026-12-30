import type { ReactNode } from "react";

// Back and forward buttons, side by side right under the answers. They stay in view when the card is taller than the screen.
export function StepNav({ children }: { children: ReactNode }) {
  return (
    <div className="sticky bottom-0 -mx-4 flex items-center gap-2 bg-surface px-4 py-2 lg:-mx-6 lg:mt-1 lg:px-6">{children}</div>
  );
}
