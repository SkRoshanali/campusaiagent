import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

const apiClient = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper to get token from Zustand store (persisted in localStorage)
const getToken = () => {
  try {
    const authStore = localStorage.getItem('auth-store');
    if (!authStore) {
      console.warn('[API] No auth-store found in localStorage');
      return null;
    }
    const parsed = JSON.parse(authStore);
    const token = parsed?.state?.token || null;
    if (token) {
      console.log('[API] Token retrieved from localStorage');
    } else {
      console.warn('[API] Token is null/undefined in auth-store');
    }
    return token;
  } catch (e) {
    console.error('[API] Error reading token from localStorage:', e);
    console.error('[API] auth-store content:', localStorage.getItem('auth-store'));
    return null;
  }
};

// Helper to get refresh token
const getRefreshToken = () => {
  try {
    const authStore = localStorage.getItem('auth-store');
    if (authStore) {
      const parsed = JSON.parse(authStore);
      return parsed?.state?.refreshToken || null;
    }
  } catch (e) {
    console.error('Error reading refresh token:', e);
  }
  return null;
};

// Add request interceptor to include token
apiClient.interceptors.request.use(
  (config) => {
    const token = getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Add response interceptor to handle token refresh
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      const refreshToken = getRefreshToken();

      if (refreshToken) {
        try {
          const response = await axios.post(`${API_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });

          // Update tokens in localStorage
          const authStore = localStorage.getItem('auth-store');
          if (authStore) {
            const parsed = JSON.parse(authStore);
            parsed.state.token = response.data.access_token;
            parsed.state.refreshToken = response.data.refresh_token;
            localStorage.setItem('auth-store', JSON.stringify(parsed));
          }

          apiClient.defaults.headers.common[
            'Authorization'
          ] = `Bearer ${response.data.access_token}`;
          return apiClient(originalRequest);
        } catch (refreshError) {
          // Clear auth store on refresh failure
          localStorage.removeItem('auth-store');
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      }
    }

    return Promise.reject(error);
  }
);

/**
 * Generic API call function
 * @param {string} endpoint - API endpoint (e.g., '/auth/login')
 * @param {object} options - Request options (method, body, etc.)
 * @returns {Promise} Response data
 */
export const apiCall = async (endpoint, options = {}) => {
  const method = options.method || 'GET';
  const config = {
    method,
    url: endpoint,
    ...options,
  };

  if (options.body && typeof options.body === 'string') {
    config.data = JSON.parse(options.body);
  } else if (options.body) {
    config.data = options.body;
  }

  try {
    const response = await apiClient(config);
    return response.data;
  } catch (error) {
    throw new Error(error.response?.data?.detail || error.message || 'API call failed');
  }
};

/**
 * Stream API response (for chat/SSE)
 * @param {string} endpoint - API endpoint
 * @param {object} options - Request options
 * @returns {Promise} Response object with body reader
 */
export const apiStream = async (endpoint, options = {}) => {
  const method = options.method || 'POST';
  const token = getToken();

  const headers = {
    'Content-Type': 'application/json',
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
    console.log('[apiStream] Authorization header set');
  } else {
    console.warn('[apiStream] No token available!');
  }

  let body = null;
  if (options.body) {
    if (typeof options.body === 'string') {
      body = options.body;
    } else {
      body = JSON.stringify(options.body);
    }
    console.log('[apiStream] Request body:', body);
  }

  console.log('[apiStream] Sending request to:', `${API_URL}${endpoint}`, {method, headers: Object.keys(headers)});

  const response = await fetch(`${API_URL}${endpoint}`, {
    method,
    headers,
    body,
  });

  console.log('[apiStream] Response status:', response.status);

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    console.error('[apiStream] Error response:', errorData);
    throw new Error(errorData.detail || `API error: ${response.statusText}`);
  }

  return response;
};

export default apiClient;
