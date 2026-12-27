import { apiClient } from './apiClient';

export const chatService = {
  async sendMessage(message, conversationId = null) {
    const res = await apiClient.post('/chat', {
      message,
      conversation_id: conversationId
    });
    return res.data;
  },

  async getConversations() {
    const res = await apiClient.get('/chat/conversations');
    return res.data;
  },

  async getMessages(conversationId) {
    const res = await apiClient.get(`/chat/conversations/${conversationId}/messages`);
    return res.data;
  }
};

