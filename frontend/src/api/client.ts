import { useAuth } from "@/store/auth";

const BASE = "/api";

export class ApiError extends Error {
  status: number;
  body: unknown;
  constructor(status: number, body: unknown, msg: string) {
    super(msg);
    this.status = status;
    this.body = body;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = useAuth.getState().token;
  const headers = new Headers(init.headers || {});
  if (!headers.has("Content-Type") && !(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) headers.set("Authorization", `Bearer ${token}`);

  const res = await fetch(`${BASE}${path}`, { ...init, headers });
  let body: unknown = null;
  const ct = res.headers.get("content-type") || "";
  try {
    body = ct.includes("application/json") ? await res.json() : await res.text();
  } catch {
    body = null;
  }
  if (!res.ok) {
    if (res.status === 401) useAuth.getState().logout();
    const detail =
      (body && typeof body === "object" && "detail" in body && (body as { detail: string }).detail) ||
      `${res.status} ${res.statusText}`;
    throw new ApiError(res.status, body, String(detail));
  }
  return body as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  del: <T>(path: string) => request<T>(path, { method: "DELETE" }),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "POST", body: body ? JSON.stringify(body) : undefined }),
  patch: <T>(path: string, body?: unknown) =>
    request<T>(path, { method: "PATCH", body: body ? JSON.stringify(body) : undefined }),
  upload: <T>(path: string, form: FormData) =>
    request<T>(path, { method: "POST", body: form }),
};
