import { useEffect, useState } from "react";
import { StateMessage } from "../../components/StateMessage";
import { ApiError, api } from "../../lib/api";
import { Days } from "./Days";
import { Findings } from "./Findings";
import { Readers } from "./Readers";
import { ScanTimes } from "./ScanTimes";
import type { Activity } from "./activity";

export function AnalysisScreen() {
  const [activity, setActivity] = useState<Activity | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<Activity>("/api/analysis/summary/")
      .then(setActivity)
      .catch((e) => setError(e instanceof ApiError ? e.message : "Could not load the activity."));
  }, []);

  if (error) return <StateMessage kind="error" title="Could not load the activity">{error}</StateMessage>;
  if (!activity) return <StateMessage kind="loading" title="Loading the activity" />;

  return (
    <div className="mx-auto max-w-4xl space-y-8 px-4 py-6 sm:space-y-10 sm:px-8 sm:py-10">
      <h1 className="text-2xl font-medium">Activity</h1>
      <Readers readers={activity.readers} />
      {activity.reads === 0 ? (
        <p className="rounded-card border bg-surface p-4 text-sm text-secondary sm:p-5">No reads yet</p>
      ) : (
        <>
          <Days days={activity.days} />
          <ScanTimes scans={activity.scans} readers={activity.readers.map((r) => r.name)} />
          <Findings findings={activity.findings} />
        </>
      )}
    </div>
  );
}
