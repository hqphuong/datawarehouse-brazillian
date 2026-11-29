const API_BASE = "/api";

async function request(path, { method = "GET", query, body, signal } = {}) {
  const url = new URL(`${API_BASE}${path}`, window.location.origin);
  Object.entries(query || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, value);
    }
  });

  const response = await fetch(url, {
    method,
    credentials: "same-origin",
    signal,
    headers: body ? { "Content-Type": "application/json" } : undefined,
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(data?.error || data?.message || `API request failed (${response.status})`);
  }
  return data;
}

export const getAuthSession = (signal) => request("/auth/me", { signal });

export const postAuthLogin = (username, password, signal) =>
  request("/auth/login", {
    method: "POST",
    body: { username, password },
    signal,
  });

export const postAuthLogout = (signal) =>
  request("/auth/logout", { method: "POST", signal });

export const getOlapMetadata = (signal) =>
  request("/olap/metadata", { signal });

export const getDashboardOverview = (query, signal) =>
  request("/dashboard/overview", { query, signal });

export const getSlaBreakdown = (query, signal) =>
  request("/analytics/sla-breakdown", { query, signal });

export const getRegions = (query, signal) =>
  request("/analytics/regions", { query, signal });

export const postOlapQuery = (body, signal) =>
  request("/olap/query", { method: "POST", body, signal });

/* ---------- DSS ---------- */

const dssQuery = (year) => (year && year !== "all" ? { year } : {});

export const getDssRoutes = (year, top = 10, signal) =>
  request("/dss/routes", { query: { ...dssQuery(year), top }, signal });

export const getDssBrief = (year, signal) =>
  request("/dss/brief", { query: dssQuery(year), signal });

export const getDssAttribution = (year, q = 0.5, signal) =>
  request("/dss/attribution", { query: { ...dssQuery(year), q }, signal });

export const getDssScenario = ({ year, route, cut }, signal) =>
  request("/dss/scenario", {
    query: {
      ...dssQuery(year),
      route,
      approval: cut.approval ?? cut.appr,
      prep: cut.prep,
      transit: cut.transit,
    },
    signal,
  });

export const getDssPromise = ({ year, route, target }, signal) =>
  request("/dss/promise", {
    query: { ...dssQuery(year), route, target },
    signal,
  });

export const getDssPromisePolicy = (year, signal) =>
  request("/dss/promise-policy", { query: dssQuery(year), signal });

export const getDssSellers = (year, signal) =>
  request("/dss/sellers", { query: dssQuery(year), signal });

export const getDssPortfolio = (year, signal) =>
  request("/dss/portfolio", { query: dssQuery(year), signal });

export const getDssActions = (signal) => request("/dss/actions", { signal });

export const postDssAction = (body, signal) =>
  request("/dss/actions", { method: "POST", body, signal });

export const patchDssAction = (id, status, signal) =>
  request(`/dss/actions/${id}`, { method: "PATCH", body: { status }, signal });

/* ---------- Export (Power BI) ---------- */

export function buildExportUrl(path, query) {
  const url = new URL(`${API_BASE}/export${path}`, window.location.origin);
  Object.entries(query || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, value);
    }
  });
  return url.toString();
}

function filenameFromDisposition(header, fallback) {
  if (!header) return fallback;
  const match = header.match(/filename="?([^";]+)"?/i);
  return match?.[1] || fallback;
}

export async function downloadExport(path, { query, fallbackFilename, signal } = {}) {
  const url = buildExportUrl(path, query);
  const response = await fetch(url, {
    method: "GET",
    credentials: "same-origin",
    signal,
  });
  if (!response.ok) {
    let message = `Xuất dữ liệu thất bại (${response.status})`;
    try {
      const data = await response.json();
      message = data?.message || data?.error || message;
    } catch {
      // Non-JSON error response (e.g. proxy error when backend is down)
    }
    throw new Error(message);
  }
  const blob = await response.blob();
  const filename = filenameFromDisposition(
    response.headers.get("Content-Disposition"),
    fallbackFilename || "export.csv",
  );
  const objectUrl = URL.createObjectURL(blob);
  try {
    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
  } finally {
    URL.revokeObjectURL(objectUrl);
  }
  return filename;
}