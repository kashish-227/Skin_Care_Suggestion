import { apiClient } from './apiClient';

export const profileService = {
  async getProfile() {
    const res = await apiClient.get('/profile/me');
    return res.data;
  },

  async updateProfile(profileData) {
    const res = await apiClient.put('/profile/me', profileData);
    return res.data;
  }
};

