// frontend/src/api/api.js
// Unified API helper for Issues, Comments, SLA, Reports, and Notifications

const BASE_URL =
  import.meta?.env?.VITE_API_URL || "http://127.0.0.1:8000/api";

async function http(path, options = {}) {
  const url = `${BASE_URL}${path}`;
  const opts = {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  };

  const res = await fetch(url, opts);
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}${text ? `: ${text}` : ""}`);
  }

  if (res.status === 204) return null;
  return res.json();
}

const api = {
  get: async (path, options = {}) => {
    if (options.responseType === "blob") {
      const res = await fetch(`${BASE_URL}${path}`);
      if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
      return { data: await res.blob() };
    }
    return { data: await http(path) };
  },
  post: async (path, body) => ({
    data: await http(path, { method: "POST", body: JSON.stringify(body || {}) }),
  }),
  patch: async (path, body) => ({
    data: await http(path, { method: "PATCH", body: JSON.stringify(body || {}) }),
  }),
};

export default api;

// ----- ISSUES -----
export function getIssues() {
  return http("/issues");
}

export function createIssue(payload) {
  return http("/issues", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateIssueStatus(issueId, status) {
  return http(`/issues/${issueId}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

// ----- COMMENTS -----
export function addComment(issueId, text) {
  return http(`/issues/${issueId}/comments`, {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}

// ----- SLA & REPORTS -----
export function scanSLA() {
  return http("/sla/scan", { method: "POST" });
}

export function getSLAReport() {
  return http("/reports/sla");
}

export function getPriorityReport() {
  return http("/reports/priority");
}

export function getStatusReport() {
  return http("/reports/status");
}

export function getExportUrl() {
  return `${BASE_URL}/reports/export`;
}

// ----- NOTIFICATIONS -----
export async function getNotifications(userId) {
  try {
    const query = userId ? `?user_id=${userId}` : "";
    return await http(`/notifications${query}`);
  } catch {
    return [];
  }
}
