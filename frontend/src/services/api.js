import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000/api';

const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 120000,
});

// Upload image
export const uploadImage = async (file) => {
  const formData = new FormData();
  formData.append('image', file);

  try {
    const response = await apiClient.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 120000,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// Get fraud detection results
export const getResults = async (imageId) => {
  try {
    const response = await apiClient.get(`/results/${imageId}`, {
      timeout: 120000,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

// Poll for results (with retry logic)
export const pollResults = async (imageId, maxAttempts = 30, interval = 1000) => {
  let attempts = 0;

  return new Promise((resolve, reject) => {
    const pollInterval = setInterval(async () => {
      attempts++;

      try {
        const results = await getResults(imageId);
        
        if (results.status === 'completed') {
          clearInterval(pollInterval);
          resolve(results);
        } else if (attempts >= maxAttempts) {
          clearInterval(pollInterval);
          reject(new Error('Analysis timeout - please try again'));
        }
      } catch (error) {
        if (attempts >= maxAttempts) {
          clearInterval(pollInterval);
          reject(error);
        }
      }
    }, interval);
  });
};

// Get health status
export const getHealthStatus = async () => {
  try {
    const response = await apiClient.get('/health', {
      timeout: 120000,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || error.message;
  }
};

export default apiClient;
