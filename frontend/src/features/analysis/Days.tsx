import { Columns } from "./Columns";
import { day, plural, type DayActivity } from "./activity";

export function Days({ days }: { days: DayActivity[] }) {
  return (
    <section aria-labelledby="days">
      <h2 id="days" className="text-lg font-medium">
        Reads per day (UTC)
      </h2>
      <div className="mt-4 rounded-card border bg-surface p-4 sm:p-5">
        <Columns items={days.map((d) => ({ key: d.date, value: d.reads, title: day(d.date) }))} format={(n) => plural(n, "read")} />
      </div>
    </section>
  );
}
