import type { ButtonHTMLAttributes } from "react";

type Variant = "primary" | "secondary" | "quiet";

const styles: Record<Variant, string> = {
  primary: "bg-signal text-on-signal hover:bg-signal/90 disabled:bg-raised disabled:text-muted",
  secondary: "border bg-surface text-ink hover:bg-raised disabled:text-muted",
  quiet: "text-secondary hover:bg-raised hover:text-ink disabled:text-muted",
};

export function Button({ variant = "secondary", className = "", ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }) {
  return (
    <button
      {...props}
      className={`min-h-11 rounded-control px-5 text-base font-medium transition-colors duration-150 ${styles[variant]} ${className}`}
    />
  );
}
