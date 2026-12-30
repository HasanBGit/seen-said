// A share from 0 to 1. Decoration only: the number is always written next to it.
export function Bar({ share }: { share: number }) {
  return (
    <div aria-hidden="true" className="h-2 w-full overflow-hidden rounded-badge bg-raised">
      <div className="h-full rounded-badge bg-secondary" style={{ width: `${share * 100}%` }} />
    </div>
  );
}
