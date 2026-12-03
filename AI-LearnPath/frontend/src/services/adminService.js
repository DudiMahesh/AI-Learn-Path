import api from './api';

export const adminService = {
  getAdminStats: () => api.get('/api/admin/stats').then(r => r.data?.data ?? r.data),
  getStats: () => api.get('/api/admin/stats').then(r => r.data?.data ?? r.data),
  getUsers: () => api.get('/api/admin/users').then(r => r.data?.data ?? r.data),
  getUserCount: () => api.get('/api/admin/users').then(r => (r.data?.data ?? r.data)?.length || 0),
  deleteUser: (userId) => api.delete(`/api/admin/users/${userId}`).then(r => r.data?.data ?? r.data),
};
