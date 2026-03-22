import axios from 'axios';

const API_URL = process.env.REACT_APP_BACKEND_URL || 'http://localhost:8001';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('signalforge_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('signalforge_token');
      window.location.href = '/auth';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email, password) => api.post('/api/auth/login', { email, password }),
  register: (data) => api.post('/api/auth/register', data),
  me: () => api.get('/api/auth/me'),
  workspaces: () => api.get('/api/auth/workspaces'),
};

// Workspace API
export const workspaceAPI = {
  create: (data) => api.post('/api/workspaces', data),
  get: (id) => api.get(`/api/workspaces/${id}`),
  update: (id, data) => api.put(`/api/workspaces/${id}`, data),
  members: (id) => api.get(`/api/workspaces/${id}/members`),
};

// Source API
export const sourceAPI = {
  list: (workspaceId, activeOnly = false) =>
    api.get('/api/sources', { params: { workspace_id: workspaceId, active_only: activeOnly } }),
  create: (data) => api.post('/api/sources', data),
  get: (id) => api.get(`/api/sources/${id}`),
  update: (id, data) => api.put(`/api/sources/${id}`, data),
  delete: (id) => api.delete(`/api/sources/${id}`),
  fetch: (id) => api.post(`/api/sources/${id}/fetch`),
  runIngestion: (workspaceId) =>
    api.post('/api/sources/run-ingestion', null, { params: { workspace_id: workspaceId } }),
};

// Story API
export const storyAPI = {
  items: (workspaceId, status, skip = 0, limit = 50) =>
    api.get('/api/stories/items', { 
      params: { workspace_id: workspaceId, item_status: status, skip, limit } 
    }),
  clusters: (workspaceId, status, verificationStatus, skip = 0, limit = 50) =>
    api.get('/api/stories/clusters', { 
      params: { 
        workspace_id: workspaceId, 
        cluster_status: status, 
        verification_status: verificationStatus,
        skip, 
        limit 
      } 
    }),
  cluster: (id) => api.get(`/api/stories/clusters/${id}`),
  runClustering: (workspaceId) =>
    api.post('/api/stories/run-clustering', null, { params: { workspace_id: workspaceId } }),
  verify: (clusterId) => api.post(`/api/stories/clusters/${clusterId}/verify`),
  review: (clusterId, data) => api.post(`/api/stories/clusters/${clusterId}/review`, data),
  runVerification: (workspaceId) =>
    api.post('/api/stories/run-verification', null, { params: { workspace_id: workspaceId } }),
};

// Content API
export const contentAPI = {
  generatePost: (data) => api.post('/api/content/generate-post', data),
  posts: (workspaceId, status, platform, limit = 50) =>
    api.get('/api/content/posts', { 
      params: { workspace_id: workspaceId, post_status: status, platform, limit } 
    }),
  post: (id) => api.get(`/api/content/posts/${id}`),
  updatePost: (id, data) => api.put(`/api/content/posts/${id}`, data),
  generateImage: (data) => api.post('/api/content/generate-image', data),
  assets: (workspaceId, clusterId, limit = 50) =>
    api.get('/api/content/assets', { 
      params: { workspace_id: workspaceId, cluster_id: clusterId, limit } 
    }),
  generateAudioScript: (data) => api.post('/api/content/generate-audio-script', data),
  audioStrategy: (clusterId, platform) =>
    api.get(`/api/content/audio-strategy/${clusterId}`, { params: { platform } }),
};

// Schedule API
export const scheduleAPI = {
  create: (data) => api.post('/api/schedule', data),
  autoSchedule: (postId, accountId) =>
    api.post('/api/schedule/auto-schedule', null, { params: { post_id: postId, account_id: accountId } }),
  queue: (workspaceId, accountId, daysAhead = 7) =>
    api.get('/api/schedule/queue', { 
      params: { workspace_id: workspaceId, account_id: accountId, days_ahead: daysAhead } 
    }),
  reschedule: (id, newTime) => api.put(`/api/schedule/${id}/reschedule`, { new_time: newTime }),
  cancel: (id) => api.delete(`/api/schedule/${id}`),
  logs: (workspaceId, accountId, status, limit = 100) =>
    api.get('/api/schedule/logs', { 
      params: { workspace_id: workspaceId, account_id: accountId, log_status: status, limit } 
    }),
  runPublishCycle: () => api.post('/api/schedule/run-publish-cycle'),
};

// Brand API
export const brandAPI = {
  list: (workspaceId) => api.get('/api/brands', { params: { workspace_id: workspaceId } }),
  create: (data) => api.post('/api/brands', data),
  get: (id) => api.get(`/api/brands/${id}`),
  update: (id, data) => api.put(`/api/brands/${id}`, data),
  accounts: (brandId) => api.get(`/api/brands/${brandId}/accounts`),
  createAccount: (brandId, data) => api.post(`/api/brands/${brandId}/accounts`, data),
  getAccount: (accountId) => api.get(`/api/brands/accounts/${accountId}`),
  updateAccount: (accountId, data) => api.put(`/api/brands/accounts/${accountId}`, data),
  mockConnect: (accountId) => api.post(`/api/brands/accounts/${accountId}/mock-connect`),
  disconnect: (accountId) => api.post(`/api/brands/accounts/${accountId}/disconnect`),
  deleteAccount: (accountId) => api.delete(`/api/brands/accounts/${accountId}`),
  workspaceAccounts: (workspaceId, platform) =>
    api.get(`/api/brands/workspace/${workspaceId}/accounts`, { params: { platform } }),
};

// Analytics API
export const analyticsAPI = {
  dashboard: (workspaceId, days = 7) =>
    api.get('/api/analytics/dashboard', { params: { workspace_id: workspaceId, days } }),
  sources: (workspaceId, days = 30) =>
    api.get('/api/analytics/sources', { params: { workspace_id: workspaceId, days } }),
  posting: (workspaceId, accountId, days = 30) =>
    api.get('/api/analytics/posting', { params: { workspace_id: workspaceId, account_id: accountId, days } }),
  topContent: (workspaceId, metric = 'engagement_rate', limit = 10) =>
    api.get('/api/analytics/top-content', { params: { workspace_id: workspaceId, metric, limit } }),
  trends: (workspaceId, days = 7) =>
    api.get('/api/analytics/trends', { params: { workspace_id: workspaceId, days } }),
};

// Health API
export const healthAPI = {
  check: () => api.get('/api/health'),
  stats: () => api.get('/api/stats'),
};

export default api;
