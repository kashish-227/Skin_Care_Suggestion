import { apiClient } from './apiClient';

export const routineService = {
  async getActiveRoutine() {
    const res = await apiClient.get('/routine');
    return res.data;
  },

  async generateRoutine(routineName = 'Personalized Routine') {
    const res = await apiClient.post('/routine/generate', {
      routine_name: routineName,
      include_existing_products: true
    });
    return res.data;
  },

  async updateRoutine(routineId, routineData) {
    const res = await apiClient.put(`/routine/${routineId}`, routineData);
    return res.data;
  }
};

