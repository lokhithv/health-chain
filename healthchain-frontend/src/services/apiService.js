import axios from 'axios';

// API base URLs from environment variables
const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
const BLOCKCHAIN_API_URL = import.meta.env.VITE_BLOCKCHAIN_API_URL || 'http://localhost:3001/api/blockchain';

// Create axios instances
const fitnessApi = axios.create({
  baseURL: FITNESS_API_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

const blockchainApi = axios.create({
  baseURL: BLOCKCHAIN_API_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Fitness API Service
export const fitnessApiService = {
  // Health check
  async healthCheck() {
    try {
      const response = await fitnessApi.get('/health');
      return response.data;
    } catch (error) {
      console.error('Health check failed:', error);
      throw error;
    }
  },

  // Google Fit integration
  async getGoogleFitAuthUrl() {
    try {
      const response = await fitnessApi.get('/api/google-fit/auth');
      return response.data;
    } catch (error) {
      console.error('Google Fit auth URL failed:', error);
      throw error;
    }
  },

  async getGoogleFitData(userId) {
    try {
      const response = await fitnessApi.get(`/api/google-fit/data/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Google Fit data fetch failed:', error);
      throw error;
    }
  },

  async syncGoogleFitToBlockchain(userId) {
    try {
      const response = await fitnessApi.post(`/api/google-fit/sync-blockchain/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Google Fit blockchain sync failed:', error);
      throw error;
    }
  },

  // Fitbit integration
  async getFitbitAuthUrl() {
    try {
      const response = await fitnessApi.get('/api/fitbit/auth');
      return response.data;
    } catch (error) {
      console.error('Fitbit auth URL failed:', error);
      throw error;
    }
  },

  async getFitbitData(userId) {
    try {
      const response = await fitnessApi.get(`/api/fitbit/data/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Fitbit data fetch failed:', error);
      throw error;
    }
  },

  async getFitbitWeeklySummary(userId) {
    try {
      const response = await fitnessApi.get(`/api/fitbit/weekly/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Fitbit weekly summary failed:', error);
      throw error;
    }
  },

  // Apple Health integration (mock)
  async getAppleHealthData(userId) {
    try {
      const response = await fitnessApi.get(`/api/apple-health/data/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Apple Health data fetch failed:', error);
      throw error;
    }
  },

  async getAppleHealthWeeklySummary(userId) {
    try {
      const response = await fitnessApi.get(`/api/apple-health/weekly/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Apple Health weekly summary failed:', error);
      throw error;
    }
  },

  // Fraud detection
  async analyzeFitnessData(userId, fitnessData) {
    try {
      const response = await fitnessApi.post('/api/fraud-detection/analyze', {
        userId,
        fitnessData
      });
      return response.data;
    } catch (error) {
      console.error('Fraud detection analysis failed:', error);
      throw error;
    }
  },

  async getRiskProfile(userId) {
    try {
      const response = await fitnessApi.get(`/api/fraud-detection/risk-profile/${userId}`);
      return response.data;
    } catch (error) {
      console.error('Risk profile fetch failed:', error);
      throw error;
    }
  }
};

// Blockchain API Service
export const blockchainApiService = {
  // Policy management
  async getPolicy(policyId) {
    try {
      const response = await blockchainApi.get(`/policy/${policyId}`);
      return response.data;
    } catch (error) {
      console.error('Policy fetch failed:', error);
      throw error;
    }
  },

  async createPolicy(policyData) {
    try {
      const response = await blockchainApi.post('/policy', policyData);
      return response.data;
    } catch (error) {
      console.error('Policy creation failed:', error);
      throw error;
    }
  },

  // Claims management
  async submitClaim(claimData) {
    try {
      const response = await blockchainApi.post('/claim', claimData);
      return response.data;
    } catch (error) {
      console.error('Claim submission failed:', error);
      throw error;
    }
  },

  // Wellness and fitness data
  async getWellnessSummary(userAddress) {
    try {
      const response = await blockchainApi.get(`/wellness/${userAddress}`);
      return response.data;
    } catch (error) {
      console.error('Wellness summary fetch failed:', error);
      throw error;
    }
  },

  async updateFitnessData(fitnessData) {
    try {
      const response = await blockchainApi.post('/fitness-data', fitnessData);
      return response.data;
    } catch (error) {
      console.error('Fitness data update failed:', error);
      throw error;
    }
  },

  // Premium discounts
  async calculateDiscount(userAddress) {
    try {
      const response = await blockchainApi.get(`/discount/${userAddress}`);
      return response.data;
    } catch (error) {
      console.error('Discount calculation failed:', error);
      throw error;
    }
  }
};

// Integration test service
export const integrationTestService = {
  async testAllConnections() {
    const results = {
      fitnessApi: { status: 'unknown', error: null },
      blockchainConnection: { status: 'unknown', error: null },
      contractInteraction: { status: 'unknown', error: null }
    };

    // Test fitness API health
    try {
      await fitnessApiService.healthCheck();
      results.fitnessApi.status = 'success';
    } catch (error) {
      results.fitnessApi.status = 'failed';
      results.fitnessApi.error = error.message;
    }

    // Test blockchain API connection
    try {
      // Try to get a policy (this will test blockchain connectivity)
      await blockchainApiService.getPolicy(1);
      results.blockchainConnection.status = 'success';
    } catch (error) {
      results.blockchainConnection.status = 'failed';
      results.blockchainConnection.error = error.message;
    }

    // Test contract interaction
    try {
      // Try to get wellness summary for a test address
      await blockchainApiService.getWellnessSummary('0x0000000000000000000000000000000000000000');
      results.contractInteraction.status = 'success';
    } catch (error) {
      results.contractInteraction.status = 'failed';
      results.contractInteraction.error = error.message;
    }

    return results;
  }
};

export default {
  fitnessApiService,
  blockchainApiService,
  integrationTestService
};
