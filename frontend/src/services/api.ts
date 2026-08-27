import axios from 'axios';
import type { DNSQuery, DomainCheckResult, AnalyticsSummary, ListEntry, Settings } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authApi = {
  login: async (email: string, password: string) => {
    // URLSearchParams for OAuth2PasswordRequestForm if backend uses it, or regular JSON
    // Our backend expects JSON according to Pydantic model LoginRequest
    const { data } = await api.post('/auth/login', { email, password });
    return data;
  },
  googleLogin: async (token: string) => {
    const { data } = await api.post('/auth/google', { token });
    return data;
  }
};

export const queriesApi = {
  getRecent: async (limit = 50): Promise<DNSQuery[]> => {
    const { data } = await api.get(`/queries/recent?limit=${limit}`);
    return data;
  },
  markFalsePositive: async (id: string): Promise<{message: string, domain: string}> => {
    const { data } = await api.post(`/queries/${id}/false-positive`);
    return data;
  }
};

export const lookupApi = {
  checkDomain: async (domain: string): Promise<DomainCheckResult> => {
    const { data } = await api.post('/lookup', { domain });
    return data;
  }
};

export const analyticsApi = {
  getSummary: async (): Promise<AnalyticsSummary> => {
    const { data } = await api.get('/analytics/summary');
    return data;
  }
};

export const listsApi = {
  getList: async (listType: 'blocklist' | 'allowlist'): Promise<ListEntry[]> => {
    const { data } = await api.get(`/lists/${listType}`);
    return data;
  },
  addEntry: async (domain: string, listType: 'blocklist' | 'allowlist', reason: string): Promise<ListEntry> => {
    const { data } = await api.post('/lists', { domain, listType, reason });
    return data;
  },
  removeEntry: async (id: string): Promise<void> => {
    await api.delete(`/lists/${id}`);
  }
};

export const settingsApi = {
  get: async (): Promise<Settings> => {
    const { data } = await api.get('/settings');
    return data;
  },
  update: async (updates: Partial<Settings>): Promise<Settings> => {
    const { data } = await api.patch('/settings', updates);
    return data;
  }
};

export const incidentsApi = {
  getAll: async () => {
    const { data } = await api.get('/incidents/');
    return data;
  },
  updateStatus: async (id: string, status: 'active' | 'resolved') => {
    const { data } = await api.patch(`/incidents/${id}`, { status });
    return data;
  }
};

export const devicesApi = {
  getAll: async () => {
    const { data } = await api.get('/devices');
    return data;
  },
  updateDevice: async (id: string, displayName: string) => {
    const { data } = await api.patch(`/devices/${id}`, { displayName });
    return data;
  }
};

export const threatsApi = {
  getAll: async () => {
    const { data } = await api.get('/threats');
    return data; // Now returns { totalIndicators, feeds, threats }
  }
};
