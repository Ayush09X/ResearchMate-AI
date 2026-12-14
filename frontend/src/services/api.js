const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const data = await res.json();
      message = data.detail || data.message || message;
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  health: () => request('/health'),

  listDocuments: () => request('/documents'),
  getDocument: (docId) => request(`/documents/${docId}`),
  getPdfFileUrl: (docId) => `${API_BASE}/documents/${docId}/file`,
  deleteDocument: (docId) => request(`/documents/${docId}`, { method: 'DELETE' }),

  uploadDocument: async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return request('/documents/upload', {
      method: 'POST',
      body: formData,
    });
  },

  queryRag: (payload) =>
    request('/rag/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  sendChat: (payload) =>
    request('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  listConversations: () => request('/chat/conversations'),
  getConversation: (id) => request(`/chat/conversations/${id}`),

  summarizeDocument: (docId) =>
    request(`/documents/${docId}/summary`, { method: 'POST' }),

  extractInsights: (docId) =>
    request(`/documents/${docId}/insights`, { method: 'POST' }),

  explainTerm: (payload) =>
    request('/terminology/explain', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  comparePapers: (docIds) =>
    request('/compare', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ doc_ids: docIds }),
    }),

  getExperimentResults: () => request('/experiments/results'),

  getSettings: () => request('/settings'),
  updateSettings: (payload) =>
    request('/settings', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
};
