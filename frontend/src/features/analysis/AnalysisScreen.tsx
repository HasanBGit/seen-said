import { useEffect, useState } from "react";
import { StateMessage } from "../../components/StateMessage";
import { ApiError, api } from "../../lib/api";

interface UnderReportingRow {
  reader_id: number;
  importance: string;
  both_positive: number;
  both_negative: number;
  image_only: number;
  report_only: number;
  uncertain: number;
  under_reporting_rate: number | null;
}
interface AgreementRow {
  finding_id: string;
  scans_read_by_both: number;
  compared: number;
  uncertain_excluded: number;
  raw_agreement: number | null;
  kappa: number | null;
}
interface Summary {
  reads: number;
  under_reporting: UnderReportingRow[];
  agreement: AgreementRow[];
}

const percent = (value: number | null) => (value === null ? "n/a" : `${Math.round(value * 100)}%`);
const kappa = (value: number | null) => (value === null ? "n/a" : value.toFixed(2));
const label = (id: string) => id.replace(/_/g, " ");
const importance = (value: string) => value.replace("non_important", "non-important");
const th = "px-3 py-2 text-start text-sm font-medium text-secondary";
const td = "px-3 py-2 text-sm tabular-nums";

export function AnalysisScreen() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Summary>("/api/analysis/summary/")
      .then(setSummary)
      .catch((e) => setError(e instanceof ApiError ? e.message : "Could not load the analysis."));
  }, []);

  if (error) return <StateMessage kind="error" title="Could not load the analysis">{error}</StateMessage>;
  if (!summary) return <StateMessage kind="loading" title="Loading the analysis" />;
  if (summary.reads === 0) return <StateMessage kind="empty" title="No reads yet">Results appear here once radiologists submit reads.</StateMessage>;

  return (
    <div className="mx-auto max-w-5xl space-y-10 p-8">
      <header>
        <h1 className="text-2xl font-medium">Analysis</h1>
        <p className="mt-1 text-sm text-secondary">{summary.reads} {summary.reads === 1 ? "read" : "reads"} submitted. Uncertain answers are counted apart and never mixed into either side.</p>
      </header>

      <section aria-labelledby="ur">
        <h2 id="ur" className="text-lg font-medium">Seen but not said</h2>
        <p className="mt-1 text-sm text-secondary">Findings a radiologist saw that the report left out, by how important the finding is.</p>
        <div className="mt-4 overflow-x-auto rounded-card border">
          <table className="w-full min-w-max">
            <thead className="border-b bg-raised">
              <tr>
                <th className={th}>Reader</th><th className={th}>Importance</th><th className={th}>Both positive</th>
                <th className={th}>Both negative</th><th className={th}>Seen, not said</th><th className={th}>Said, not seen</th>
                <th className={th}>Uncertain</th><th className={th}>Share of positives not said</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {summary.under_reporting.map((r) => (
                <tr key={`${r.reader_id}-${r.importance}`}>
                  <td className={td}>#{r.reader_id}</td>
                  <td className={td}>{importance(r.importance)}</td>
                  <td className={td}>{r.both_positive}</td>
                  <td className={td}>{r.both_negative}</td>
                  <td className={`${td} ${r.image_only > 0 ? "font-medium text-omitted" : ""}`}>{r.image_only}</td>
                  <td className={td}>{r.report_only}</td>
                  <td className={td}>{r.uncertain}</td>
                  <td className={td}>{percent(r.under_reporting_rate)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section aria-labelledby="ag">
        <h2 id="ag" className="text-lg font-medium">Agreement between the two readers</h2>
        <div className="mt-4 overflow-x-auto rounded-card border">
          <table className="w-full min-w-max">
            <thead className="border-b bg-raised">
              <tr>
                <th className={th}>Finding</th><th className={th}>Read by both</th><th className={th}>Compared</th>
                <th className={th}>Uncertain, left out</th><th className={th}>Agreement</th><th className={th}>Kappa</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {summary.agreement.map((a) => (
                <tr key={a.finding_id}>
                  <td className={td}>{label(a.finding_id)}</td>
                  <td className={td}>{a.scans_read_by_both}</td>
                  <td className={td}>{a.compared}</td>
                  <td className={td}>{a.uncertain_excluded}</td>
                  <td className={td}>{percent(a.raw_agreement)}</td>
                  <td className={td}>{kappa(a.kappa)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
