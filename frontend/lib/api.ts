import axios from 'axios';

// Create a globally configured Axios instance
export const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
    // Mock Authentication Token for development
    'Authorization': 'Bearer development_token_123', 
  },
});

// Types based on Python Pydantic Schemas

export interface TopicSuggestion {
  id?: number;
  theme: string;
  description: string;
  engagement_prediction: number;
}

export interface Post {
  id: number;
  content: string;
  image_url?: string;
  platform: string;
  status: 'draft' | 'pending_approval' | 'approved' | 'published' | 'failed';
  created_at: string;
}

// API Methods
export const MarketingAPI = {
  // Topics
  suggestTopics: async (count: number = 3): Promise<TopicSuggestion[]> => {
    const response = await api.get('/suggest-topics', { params: { count } });
    return response.data;
  },
  
  // Content Generation
  generatePost: async (theme: string, platform: string, includeImage: boolean = true): Promise<Post> => {
    const response = await api.post('/generate-post', {
      theme,
      platform,
      include_image: includeImage
    });
    return response.data;
  },

  // Image Generation
  generateImage: async (topic: string, platform: string, brandStyle: string, postId?: number): Promise<{ image_url: string, post_id?: number }> => {
    const response = await api.post('/generate-image', {
      topic,
      platform,
      brand_style: brandStyle,
      post_id: postId
    });
    return response.data;
  },

  // Approvals
  approvePost: async (postId: number, approved: boolean, comments?: string, scheduledFor?: string): Promise<any> => {
    const response = await api.post('/approve-post', {
      post_id: postId,
      approved,
      comments,
      scheduled_for: scheduledFor
    });
    return response.data;
  },

  // Publishing
  publishPost: async (postId: number, scheduledFor?: string): Promise<any> => {
    const response = await api.post('/publish-post', {
      post_id: postId,
      scheduled_for: scheduledFor
    });
    return response.data;
  }
};
