export async function apiFetch(url: string, options: RequestInit = {}) {
  // Base URL for backend API. Set NEXT_PUBLIC_API_URL in .env.local when needed.
  const BASE = (process.env.NEXT_PUBLIC_API_URL as string) || "http://localhost:8000";

  // If caller passed a relative API path like `/api/...`, prefix with BASE.
  const finalUrl = url.startsWith("/api") ? `${BASE}${url}` : url;

  // Always include cookies
  options.credentials = "include";

  let response = await fetch(finalUrl, options);

  // If not authenticated → try auto refresh
  if (response.status === 401) {
    const refresh = await fetch(`${BASE}/api/token/refresh/`, {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({}), // IMPORTANT for Django SimpleJWT
    });

    if (refresh.ok) {
      // Retry original request
      response = await fetch(finalUrl, options);
    } else {
      throw new Error("NOT_AUTHENTICATED");
    }
  }

  if (!response.ok) {
    const data = await response.json().catch(() => ({}));
    throw new Error(data.detail || "Request failed");
  }

  return response.json();
}
