import { apiClient } from './apiClient';

export const productService = {
  async researchProducts(category, skincareGoal = '', maxResults = 5) {
    const res = await apiClient.post('/products/research', {
      category,
      skincare_goal: skincareGoal,
      max_results: maxResults
    });
    return res.data;
  },

  async getUserProducts() {
    const res = await apiClient.get('/user-products');
    return res.data;
  },

  async addUserProduct(productData) {
    const res = await apiClient.post('/user-products', productData);
    return res.data;
  },

  async updateUserProduct(id, productData) {
    const res = await apiClient.put(`/user-products/${id}`, productData);
    return res.data;
  },

  async deleteUserProduct(id) {
    const res = await apiClient.delete(`/user-products/${id}`);
    return res.data;
  },

  async logProductUsage(productId, usageData) {
    const res = await apiClient.post(`/user-products/${productId}/usage`, usageData);
    return res.data;
  },

  async getProductUsage(productId) {
    const res = await apiClient.get(`/user-products/${productId}/usage`);
    return res.data;
  }
};

