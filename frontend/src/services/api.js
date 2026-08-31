import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT access token to protected requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token expiry / unauthenticated
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response && error.response.status === 401) {
      // If 401 received on a protected route, token is invalid or expired
      const isAuthUrl = error.config.url.includes('/auth/login/') || error.config.url.includes('/auth/register/');
      if (!isAuthUrl) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('bb_user');
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: async (credentials) => {
    const res = await api.post('/auth/login/', credentials);
    return res.data;
  },
  register: async (userData) => {
    const res = await api.post('/auth/register/', userData);
    return res.data;
  },
  getProtected: async () => {
    const res = await api.get('/auth/protected/');
    return res.data;
  },
};

export const financeApi = {
  getIncomes: () => api.get('/incomes/').then((res) => res.data),
  createIncome: (data) => api.post('/incomes/', data).then((res) => res.data),
  getExpenses: () => api.get('/expenses/').then((res) => res.data),
  createExpense: (data) => api.post('/expenses/', data).then((res) => res.data),
  getBudgets: () => api.get('/budgets/').then((res) => res.data),
  createBudget: (data) => api.post('/budgets/', data).then((res) => res.data),
  getSavingsGoals: () => api.get('/savings-goals/').then((res) => res.data),
  createSavingsGoal: (data) => api.post('/savings-goals/', data).then((res) => res.data),
  getNotifications: () => api.get('/notifications/').then((res) => res.data),
  getReports: () => api.get('/reports/').then((res) => res.data),
};

export default api;
