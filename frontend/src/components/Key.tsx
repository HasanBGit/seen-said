// A small key label. Hidden on small screens, where there is no keyboard to press it on.
export function Key({ children }: { children: string }) {
  return (
    <kbd aria-hidden="true" className="hidden h-5 min-w-5 items-center justify-center rounded-badge border px-1 font-mono text-xs text-muted md:inline-flex">
      {children}
    </kbd>
  );
}
