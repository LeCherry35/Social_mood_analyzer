import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 300000,
});

api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    const errorMessage = error.response?.data?.message || error.message || 'An error occurred';
    console.error('API Error:', errorMessage);
    return Promise.reject(error);
  }
);

export const submitAnalysis = async (query, date_from, date_to) => {
  try {
    const response = await api.post('/collect', {
      query,
      date_from,
      date_to
    });
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const getAnalytics = async () => {
  try {
    const response = await api.get('/analytics');
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const getRequestInfo = async () => {
  try {
    const response = await api.get('/request-info');
    return response.data;
  } catch (error) {
    throw error;
  }
};

export default api;
