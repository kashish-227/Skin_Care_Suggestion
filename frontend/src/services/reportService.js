import { apiClient } from './apiClient';

export const reportService = {
  async getWeeklyReport() {
    const res = await apiClient.get('/reports/weekly');
    return res.data;
  },

  async getMonthlyReport() {
    const res = await apiClient.get('/reports/monthly');
    return res.data;
  }
};

