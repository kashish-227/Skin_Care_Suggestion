import { apiClient } from './apiClient';

export const trackingService = {
  async submitDailyLog(formData) {
    const res = await apiClient.post('/tracking/daily', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },

  async getTrackingHistory() {
    const res = await apiClient.get('/tracking/history');
    return res.data;
  },

  async getEffectivenessOverview() {
    const res = await apiClient.get('/effectiveness/overview');
    return res.data;
  }
};

