import { apiClient } from './apiClient';

export const analysisService = {
  async analyzeSkin(file) {
    const formData = new FormData();
    formData.append('file', file);
    const res = await apiClient.post('/skin/analyze', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return res.data;
  },

  async listAnalyses() {
    const res = await apiClient.get('/skin/analyses');
    return res.data;
  },

  async getAnalysis(id) {
    const res = await apiClient.get(`/skin/analyses/${id}`);
    return res.data;
  }
};

