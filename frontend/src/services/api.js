import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API_BASE = `${BACKEND_URL}/api`;

// Create axios instance
const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (userData) => api.post('/auth/register', userData),
  login: (credentials) => api.post('/auth/login', credentials),
  getMe: () => api.get('/auth/me'),
  changePassword: (passwordData) => api.post('/auth/change-password', passwordData),
  logout: () => api.post('/auth/logout'),
};

// Users API
export const usersAPI = {
  getUsers: (params) => api.get('/users/', { params }),
  getUserById: (id) => api.get(`/users/${id}`),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  updateUserStatus: (id, status) => api.put(`/users/${id}/status`, null, { params: { new_status: status } }),
  searchUsers: (query, role) => api.get('/users/search', { params: { q: query, role } }),
  getUsersByRole: (role, status) => api.get(`/users/role/${role}`, { params: { status } }),
};

// Shops API
export const shopsAPI = {
  createShop: (shopData) => api.post('/shops', shopData),
  getShops: (params) => api.get('/shops', { params }),
  getShopById: (id) => api.get(`/shops/${id}`),
  updateShop: (id, data) => api.put(`/shops/${id}`, data),
  deleteShop: (id) => api.delete(`/shops/${id}`),
  searchShops: (query, city, category) => api.get('/shops/search', { params: { q: query, city, category } }),
  getShopsByOwner: (ownerId) => api.get(`/shops/owner/${ownerId}`),
};

// Vehicles API
export const vehiclesAPI = {
  createVehicle: (vehicleData) => api.post('/vehicles', vehicleData),
  getVehicles: (params) => api.get('/vehicles', { params }),
  getVehicleById: (id) => api.get(`/vehicles/${id}`),
  updateVehicle: (id, data) => api.put(`/vehicles/${id}`, data),
  deleteVehicle: (id) => api.delete(`/vehicles/${id}`),
  searchVehicles: (query) => api.get('/vehicles/search', { params: { q: query } }),
  getVehiclesByOwner: (ownerId, status) => api.get(`/vehicles/owner/${ownerId}`, { params: { status } }),
  getVehiclesNeedingMaintenance: () => api.get('/vehicles/maintenance/due'),
};

// Feedback API
export const feedbackAPI = {
  createFeedback: (feedbackData) => api.post('/feedback', feedbackData),
  getFeedback: (params) => api.get('/feedback', { params }),
  getFeedbackById: (id) => api.get(`/feedback/${id}`),
  updateFeedback: (id, data) => api.put(`/feedback/${id}`, data),
  getShopFeedbackStats: (shopId) => api.get(`/feedback/shop/${shopId}/stats`),
};

// Contact Requests API
export const contactRequestsAPI = {
  createContactRequest: (requestData) => api.post('/contact-requests', requestData),
  getContactRequests: (params) => api.get('/contact-requests', { params }),
  getContactRequestById: (id) => api.get(`/contact-requests/${id}`),
  respondToContactRequest: (id, response) => api.post(`/contact-requests/${id}/respond`, response),
  getPendingRequestsCount: () => api.get('/contact-requests/pending/count'),
};

// Notifications API
export const notificationsAPI = {
  getNotifications: (params) => api.get('/notifications', { params }),
  getUnreadCount: () => api.get('/notifications/unread/count'),
  markAsRead: (id) => api.put(`/notifications/${id}/read`),
  markAllAsRead: () => api.put('/notifications/read-all'),
  deleteNotification: (id) => api.delete(`/notifications/${id}`),
  getRecentNotifications: (limit) => api.get('/notifications/recent', { params: { limit } }),
};

// Dashboard API
export const dashboardAPI = {
  getStats: () => api.get('/dashboard/stats'),
  getRecentActivity: () => api.get('/dashboard/recent-activity'),
};

export default api;