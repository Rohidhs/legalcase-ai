import { apiFetch, setTokens, clearTokens } from "@/lib/api";
import type { User } from "@/types";

interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export async function registerUser(input: { email: string; password: string; full_name?: string }) {
  return apiFetch<User>("/auth/register", {
    method: "POST",
    skipAuth: true,
    body: JSON.stringify(input),
  });
}

export async function loginUser(email: string, password: string) {
  const body = new URLSearchParams({ username: email, password });
  const data = await apiFetch<TokenResponse>("/auth/login", {
    method: "POST",
    skipAuth: true,
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  setTokens(data.access_token, data.refresh_token);
  return data;
}

export async function fetchCurrentUser() {
  return apiFetch<User>("/auth/me");
}

export function logoutUser() {
  clearTokens();
}
