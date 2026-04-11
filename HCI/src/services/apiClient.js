// apiClient.js
import axios from 'axios';

// Create axios instance with base configuration
const apiClient = axios.create({
  baseURL: 'http://localhost:8000', // Adjust this to your FastAPI server URL
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token if needed
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle common errors
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API Functions

// Proposals API
export const fetchProposals = async () => {
  try {
    const response = await apiClient.get('/proposals');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch proposals: ${error.message}`);
  }
};

export const submitResponse = async (responseData) => {
  try {
    const response = await apiClient.post('/response', responseData);
    return response.data;
  } catch (error) {
    throw new Error(`Failed to submit response: ${error.message}`);
  }
};

export const triggerEvaluation = async () => {
  try {
    const response = await apiClient.post('/evaluate');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to trigger evaluation: ${error.message}`);
  }
};

export const emergencyStop = async () => {
  try {
    const response = await apiClient.post('/emergency');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to trigger emergency stop: ${error.message}`);
  }
};

// Resources API
export const fetchResources = async () => {
  try {
    const response = await apiClient.get('/resources');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch resources: ${error.message}`);
  }
};

// Authorities API
export const fetchAuthorities = async () => {
  try {
    const response = await apiClient.get('/authorities');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch authorities: ${error.message}`);
  }
};

// Logs API
export const fetchLogs = async (params = {}) => {
  try {
    const response = await apiClient.get('/logs', { params });
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch logs: ${error.message}`);
  }
};

// Metrics API
export const fetchMetrics = async () => {
  try {
    const response = await apiClient.get('/metrics');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch metrics: ${error.message}`);
  }
};

// World Model API (for map data)
export const fetchWorldModel = async () => {
  try {
    const response = await apiClient.get('/worldmodel');
    return response.data;
  } catch (error) {
    throw new Error(`Failed to fetch world model: ${error.message}`);
  }
};

// Authentication API (if needed)
export const login = async (credentials) => {
  try {
    const response = await apiClient.post('/auth/login', credentials);
    if (response.data.token) {
      localStorage.setItem('authToken', response.data.token);
    }
    return response.data;
  } catch (error) {
    throw new Error(`Login failed: ${error.message}`);
  }
};

export const logout = async () => {
  try {
    await apiClient.post('/auth/logout');
    localStorage.removeItem('authToken');
    return { success: true };
  } catch (error) {
    localStorage.removeItem('authToken');
    throw new Error(`Logout failed: ${error.message}`);
  }
};

// Utility function to check connection status
export const checkConnection = async () => {
  try {
    const response = await apiClient.get('/health');
    return response.status === 200;
  } catch (error) {
    return false;
  }
};

// WebSocket connection (for real-time updates)
export const createWebSocket = (onMessage, onError, onClose) => {
  const wsUrl = 'ws://localhost:8000/ws'; // Adjust to your WebSocket URL
  const ws = new WebSocket(wsUrl);

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      onMessage(data);
    } catch (error) {
      console.error('Error parsing WebSocket message:', error);
    }
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
    if (onError) onError(error);
  };

  ws.onclose = () => {
    console.log('WebSocket connection closed');
    if (onClose) onClose();
  };

  return ws;
};

// Export the axios instance for direct usage if needed
export default apiClient;
