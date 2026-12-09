import { useState, type FormEvent } from "react";
import { Button } from "../../components/Button";
import { ApiError, api, type Me } from "../../lib/api";

export function LoginForm({ onLoggedIn }: { onLoggedIn: (me: Me) => void }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (event: FormEvent) => {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      onLoggedIn(await api.login(username, password));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Could not sign in. Try again.");
    } finally {
      setBusy(false);
    }
  };

  const field = "mt-1 w-full rounded-control border bg-surface px-3 py-2 text-base";
  return (
    <main className="flex min-h-dvh items-center justify-center p-6">
      <form onSubmit={submit} className="w-full max-w-sm rounded-panel border bg-surface p-8">
        <img src="/favicon.png" alt="" width={32} height={32} className="mb-4" />
        <h1 className="text-2xl font-medium">Sign in</h1>
        <p className="mt-1 text-sm text-secondary">Accounts are by invitation from the study team.</p>
        <label className="mt-6 block text-sm font-medium">
          Username
          <input className={field} value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" required />
        </label>
        <label className="mt-4 block text-sm font-medium">
          Password
          <input className={field} type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required />
        </label>
        {error && (
          <p role="alert" className="mt-4 text-sm text-danger">
            {error}
          </p>
        )}
        <Button variant="primary" type="submit" disabled={busy} className="mt-6 w-full">
          {busy ? "Signing in" : "Sign in"}
        </Button>
      </form>
    </main>
  );
}
