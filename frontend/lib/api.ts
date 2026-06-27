import Cookies from "js-cookie";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

const ACCESS_TOKEN_COOKIE = "lc_access_token";
const REFRESH_TOKEN_COOKIE = "lc_refresh_token";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function setTokens(accessToken: string, refreshToken: string) {
  // 1 day for access, 7 days for refresh — mirrors backend expiry, kept short enough
  // that a stolen cookie has a limited window.
  Cookies.set(ACCESS_TOKEN_COOKIE, accessToken, { expires: 1, sameSite: "strict" });
  Cookies.set(REFRESH_TOKEN_COOKIE, refreshToken, { expires: 7, sameSite: "strict" });
}

export function clearTokens() {
  Cookies.remove(ACCESS_TOKEN_COOKIE);
  Cookies.remove(REFRESH_TOKEN_COOKIE);
}

export function getAccessToken(): string | undefined {
  return Cookies.get(ACCESS_TOKEN_COOKIE);
}

function getRefreshToken(): string | undefined {
  return Cookies.get(REFRESH_TOKEN_COOKIE);
}

async function tryRefreshToken(): Promise<string | null> {
  const refreshToken = getRefreshToken();
  if (!refreshToken) return null;

  const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });

  if (!response.ok) {
    clearTokens();
    return null;
  }

  const data = await response.json();
  setTokens(data.access_token, data.refresh_token);
  return data.access_token as string;
}

interface RequestOptions extends RequestInit {
  skipAuth?: boolean;
}

/**
 * Core API client. Attaches the access token automatically, retries once
 * after a silent refresh on 401, and throws ApiError with the backend's
 * detail message so callers can show it directly in the UI.
 */
export async function apiFetch<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { skipAuth, headers, ...rest } = options;

  const buildHeaders = (): HeadersInit => {
    const h: Record<string, string> = { ...(headers as Record<string, string>) };
    if (!skipAuth) {
      const token = getAccessToken();
      if (token) h["Authorization"] = `Bearer ${token}`;
    }
    if (!(rest.body instanceof FormData) && !h["Content-Type"]) {
      h["Content-Type"] = "application/json";
    }
    return h;
  };

  let response = await fetch(`${API_BASE_URL}${path}`, { ...rest, headers: buildHeaders() });

  if (response.status === 401 && !skipAuth) {
    const newToken = await tryRefreshToken();
    if (newToken) {
      response = await fetch(`${API_BASE_URL}${path}`, { ...rest, headers: buildHeaders() });
    }
  }

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}`;
    try {
      const body = await response.json();
      detail = body.detail ?? detail;
    } catch {
      // response had no JSON body — keep the generic message
    }
    throw new ApiError(detail, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}
