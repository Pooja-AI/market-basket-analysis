const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {
      /* ignore parse errors */
    }
    throw new Error(detail)
  }
  return res.json()
}

export const api = {
  seedDemo: (n = 500) => request(`/api/v1/datasets/seed-demo?n=${n}`, { method: 'POST' }),

  uploadDataset: (datasetName, transactions) =>
    request('/api/v1/datasets/upload', {
      method: 'POST',
      body: JSON.stringify({ dataset_name: datasetName, transactions }),
    }),

  listDatasets: () => request('/api/v1/datasets'),

  analyze: ({ datasetId, algorithm, minSupport, minConfidence, minLift }) =>
    request('/api/v1/analyze', {
      method: 'POST',
      body: JSON.stringify({
        dataset_id: datasetId,
        algorithm,
        min_support: minSupport,
        min_confidence: minConfidence,
        min_lift: minLift,
      }),
    }),

  getRules: (runId, minLift = 0, limit = 100) =>
    request(`/api/v1/runs/${runId}/rules?min_lift=${minLift}&limit=${limit}`),

  recommend: (runId, item, topK = 5) =>
    request(`/api/v1/runs/${runId}/recommend?item=${encodeURIComponent(item)}&top_k=${topK}`),
}
