import { useCallback, useEffect, useState } from "react";
import { Button } from "../components/Button";
import { StateMessage } from "../components/StateMessage";
import { api, type Me } from "../lib/api";
import { AnalysisScreen } from "../features/analysis/AnalysisScreen";
import { LoginForm } from "../features/auth/LoginForm";
import { ReaderScreen } from "../features/reader/ReaderScreen";

type Session = { state: "loading" } | { state: "out" } | { state: "in"; me: Me } | { state: "error" };

export function App() {
  const [session, setSession] = useState<Session>({ state: "loading" });

  useEffect(() => {
    api
      .me()
      .then((me) => setSession(me ? { state: "in", me } : { state: "out" }))
      .catch(() => setSession({ state: "error" }));
  }, []);

  const signOut = useCallback(async () => {
    await api.logout();
    setSession({ state: "out" });
  }, []);

  if (session.state === "loading") return <StateMessage kind="loading" title="Loading" />;
  if (session.state === "error") return <StateMessage kind="error" title="Could not reach the server">Check your connection and reload the page.</StateMessage>;
  if (session.state === "out") return <LoginForm onLoggedIn={(me) => setSession({ state: "in", me })} />;

  const { me } = session;
  return (
    <div className="flex h-dvh flex-col">
      <header className="flex h-14 shrink-0 items-center justify-between border-b bg-surface px-4 sm:px-6">
        <span className="flex items-center gap-2 font-medium">
          <img src="/favicon.png" alt="" width={24} height={24} />
          SeenSaid
        </span>
        <span className="flex items-center gap-3 text-sm text-secondary">
          {me.username}
          <Button variant="quiet" onClick={signOut} className="min-h-9 px-3 text-sm">
            Sign out
          </Button>
        </span>
      </header>
      <main className="min-h-0 flex-1 overflow-y-auto">{me.role === "admin" ? <AnalysisScreen /> : <ReaderScreen />}</main>
    </div>
  );
}
