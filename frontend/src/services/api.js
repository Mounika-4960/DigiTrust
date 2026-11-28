const API_BASE = import.meta.env.VITE_API_URL || "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // ignore non-JSON error
    }
    throw new Error(detail);
  }
  return res.json();
}

export const api = {
  getDashboard: () => request("/dashboard"),
  markNotificationRead: (id) => request(`/notifications/${id}/read`, { method: "POST" }),
  markAllNotificationsRead: () => request("/notifications/read-all", { method: "POST" }),

  getAssets: () => request("/assets"),
  createAsset: (payload) =>
    request("/assets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  uploadAssetProof: (assetId, file) => {
    const form = new FormData();
    form.append("file", file);
    return request(`/assets/${assetId}/proof`, {
      method: "POST",
      body: form,
    });
  },
  getProofDownloadUrl: (assetId) => `${API_BASE}/assets/${assetId}/proof`,

  getVerifications: () => request("/verifications"),
  reviewAssetVerification: (assetId, payload) =>
    request(`/verifications/${assetId}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),

  getTransfers: (status) => request(status ? `/transfers?status=${encodeURIComponent(status)}` : "/transfers"),
  createTransfer: (payload) =>
    request("/transfers", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  verifyTransfer: (transferId, payload) =>
    request(`/transfers/${transferId}/verify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  consentTransfer: (transferId, payload) =>
    request(`/transfers/${transferId}/consent`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  getTransferTimeline: (transferId) => request(`/transfers/${transferId}/timeline`),

  sendVoiceTurn: (payload) =>
    request("/voice/turn", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    }),
  resetVoiceSession: (sessionId) =>
    request(`/voice/reset?session_id=${encodeURIComponent(sessionId)}`, { method: "POST" }),
};
