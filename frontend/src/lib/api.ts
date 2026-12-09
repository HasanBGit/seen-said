export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

export interface Me {
  username: string;
  role: "admin" | "radiologist";
}

function cookie(name: string): string {
  const match = document.cookie.split("; ").find((c) => c.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.split("=")[1] ?? "") : "";
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const method = init.method ?? "GET";
  const headers = new Headers(init.headers);
  if (init.body) headers.set("Content-Type", "application/json");
  if (method !== "GET") headers.set("X-CSRFToken", cookie("csrftoken"));
  const response = await fetch(path, { ...init, headers, credentials: "same-origin" });
  if (response.status === 204) return undefined as T;
  const body: unknown = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = body as { error?: string; message?: string; detail?: string };
    const fallback = response.status === 403 ? "The server refused the request. Reload the page and try again." : "Something went wrong.";
    throw new ApiError(response.status, error.error ?? "error", error.message ?? error.detail ?? fallback);
  }
  return body as T;
}

export const api = {
  async me(): Promise<Me | null> {
    try {
      return await request<Me>("/api/auth/me/");
    } catch (error) {
      if (error instanceof ApiError && (error.status === 401 || error.status === 403)) return null;
      throw error;
    }
  },
  async login(username: string, password: string): Promise<Me> {
    await request("/api/auth/csrf/");
    return request<Me>("/api/auth/login/", { method: "POST", body: JSON.stringify({ username, password }) });
  },
  logout: () => request<void>("/api/auth/logout/", { method: "POST" }),
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body: unknown) => request<T>(path, { method: "POST", body: JSON.stringify(body) }),
};
