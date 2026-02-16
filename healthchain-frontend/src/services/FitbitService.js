/**
 * FitbitService.js
 * Service for handling Fitbit API integration
 */

import axios from 'axios';

// Fitbit API constants
const FITBIT_CLIENT_ID = import.meta.env.VITE_FITBIT_CLIENT_ID || '';
const FITBIT_CLIENT_SECRET = import.meta.env.VITE_FITBIT_CLIENT_SECRET || '';
const FITBIT_REDIRECT_URI = import.meta.env.VITE_FITBIT_REDIRECT_URI || 'http://localhost:5173/fitbit-callback';
const FITBIT_AUTH_URL = 'https://www.fitbit.com/oauth2/authorize';
const FITBIT_TOKEN_URL = 'https://api.fitbit.com/oauth2/token';
const FITBIT_API_BASE_URL = 'https://api.fitbit.com/1';

// Scopes needed for the application
const FITBIT_SCOPES = [
  'activity',
  'heartrate',
  'location',
  'nutrition',
  'profile',
  'settings',
  'sleep',
  'social',
  'weight'
].join(' ');

class FitbitService {
  /**
   * Get the authorization URL for Fitbit OAuth
   * @returns {string} The authorization URL
   */
  getAuthorizationUrl() {
    if (!FITBIT_CLIENT_ID) {
      console.error('Fitbit Client ID not configured');
      return null;
    }
    
    const params = new URLSearchParams({
      client_id: FITBIT_CLIENT_ID,
      response_type: 'code',
      scope: FITBIT_SCOPES,
      redirect_uri: FITBIT_REDIRECT_URI,
    });
    
    return `${FITBIT_AUTH_URL}?${params.toString()}`;
  }

  /**
   * Exchange authorization code for access token
   * @param {string} code - The authorization code from Fitbit
   * @returns {Promise<Object>} The token response
   */
  async exchangeCodeForToken(code) {
    try {
      const basicAuth = btoa(`${FITBIT_CLIENT_ID}:${FITBIT_CLIENT_SECRET}`);
      
      const response = await axios.post(
        FITBIT_TOKEN_URL,
        new URLSearchParams({
          grant_type: 'authorization_code',
          code,
          redirect_uri: FITBIT_REDIRECT_URI,
        }).toString(),
        {
          headers: {
            'Authorization': `Basic ${basicAuth}`,
            'Content-Type': 'application/x-www-form-urlencoded',
          },
        }
      );
      
      // Store tokens in localStorage
      this.saveTokens(response.data);
      
      return response.data;
    } catch (error) {
      console.error('Error exchanging code for token:', error);
      throw error;
    }
  }

  /**
   * Save Fitbit tokens to localStorage
   * @param {Object} tokenData - The token data from Fitbit
   */
  saveTokens(tokenData) {
    localStorage.setItem('fitbit_access_token', tokenData.access_token);
    localStorage.setItem('fitbit_refresh_token', tokenData.refresh_token);
    localStorage.setItem('fitbit_token_expiry', Date.now() + (tokenData.expires_in * 1000));
    localStorage.setItem('fitbit_user_id', tokenData.user_id);
  }

  /**
   * Get stored tokens from localStorage
   * @returns {Object} The stored token data
   */
  getStoredTokens() {
    return {
      access_token: localStorage.getItem('fitbit_access_token'),
      refresh_token: localStorage.getItem('fitbit_refresh_token'),
      expires_in: localStorage.getItem('fitbit_token_expiry'),
      user_id: localStorage.getItem('fitbit_user_id'),
    };
  }

  /**
   * Check if tokens are stored and valid
   * @returns {boolean} Whether valid tokens exist
   */
  hasValidTokens() {
    const tokens = this.getStoredTokens();
    const expiry = parseInt(tokens.expires_in, 10);
    
    return (
      tokens.access_token && 
      tokens.refresh_token && 
      expiry && 
      Date.now() < expiry
    );
  }

  /**
   * Refresh the access token using the refresh token
   * @returns {Promise<Object>} The new token data
   */
  async refreshAccessToken() {
    try {
      const tokens = this.getStoredTokens();
      const basicAuth = btoa(`${FITBIT_CLIENT_ID}:${FITBIT_CLIENT_SECRET}`);
      
      const response = await axios.post(
        FITBIT_TOKEN_URL,
        new URLSearchParams({
          grant_type: 'refresh_token',
          refresh_token: tokens.refresh_token,
        }).toString(),
        {
          headers: {
            'Authorization': `Basic ${basicAuth}`,
            'Content-Type': 'application/x-www-form-urlencoded',
          },
        }
      );
      
      this.saveTokens(response.data);
      return response.data;
    } catch (error) {
      console.error('Error refreshing token:', error);
      this.clearTokens();
      throw error;
    }
  }

  /**
   * Clear stored tokens
   */
  clearTokens() {
    localStorage.removeItem('fitbit_access_token');
    localStorage.removeItem('fitbit_refresh_token');
    localStorage.removeItem('fitbit_token_expiry');
    localStorage.removeItem('fitbit_user_id');
  }

  /**
   * Get an authenticated API client
   * @returns {Promise<Object>} Axios instance with auth headers
   */
  async getApiClient() {
    if (!this.hasValidTokens()) {
      if (this.getStoredTokens().refresh_token) {
        await this.refreshAccessToken();
      } else {
        throw new Error('No valid tokens available');
      }
    }
    
    const tokens = this.getStoredTokens();
    
    return axios.create({
      baseURL: FITBIT_API_BASE_URL,
      headers: {
        'Authorization': `Bearer ${tokens.access_token}`,
      },
    });
  }

  /**
   * Get user profile information
   * @returns {Promise<Object>} User profile data
   */
  async getUserProfile() {
    try {
      const client = await this.getApiClient();
      const response = await client.get('/user/-/profile.json');
      return response.data;
    } catch (error) {
      console.error('Error fetching user profile:', error);
      throw error;
    }
  }

  /**
   * Get daily activity summary
   * @param {string} date - The date in format YYYY-MM-DD
   * @returns {Promise<Object>} Activity data
   */
  async getDailyActivitySummary(date = 'today') {
    try {
      const client = await this.getApiClient();
      const response = await client.get(`/user/-/activities/date/${date}.json`);
      return response.data;
    } catch (error) {
      console.error('Error fetching activity summary:', error);
      throw error;
    }
  }

  /**
   * Get step count for a specific date
   * @param {string} date - The date in format YYYY-MM-DD
   * @returns {Promise<number>} Step count
   */
  async getStepCount(date = 'today') {
    try {
      const activityData = await this.getDailyActivitySummary(date);
      return activityData.summary.steps;
    } catch (error) {
      console.error('Error fetching step count:', error);
      throw error;
    }
  }

  /**
   * Get sleep data for a specific date
   * @param {string} date - The date in format YYYY-MM-DD
   * @returns {Promise<Object>} Sleep data
   */
  async getSleepData(date = 'today') {
    try {
      const client = await this.getApiClient();
      const response = await client.get(`/user/-/sleep/date/${date}.json`);
      return response.data;
    } catch (error) {
      console.error('Error fetching sleep data:', error);
      throw error;
    }
  }

  /**
   * Get heart rate data for a specific date
   * @param {string} date - The date in format YYYY-MM-DD
   * @returns {Promise<Object>} Heart rate data
   */
  async getHeartRateData(date = 'today') {
    try {
      const client = await this.getApiClient();
      const response = await client.get(`/user/-/activities/heart/date/${date}/1d.json`);
      return response.data;
    } catch (error) {
      console.error('Error fetching heart rate data:', error);
      throw error;
    }
  }

  /**
   * Get workout data for a date range
   * @param {string} baseDate - The base date in format YYYY-MM-DD
   * @param {number} period - Number of days/weeks/months
   * @param {string} unit - Unit of time (1d, 7d, 30d, 1w, 1m)
   * @returns {Promise<Object>} Workout data
   */
  async getWorkoutData(baseDate = 'today', period = 1, unit = 'w') {
    try {
      const client = await this.getApiClient();
      const response = await client.get(`/user/-/activities/list.json`, {
        params: {
          beforeDate: baseDate,
          sort: 'desc',
          limit: 20,
          offset: 0
        }
      });
      
      // Filter for actual workouts (not just steps)
      const workouts = response.data.activities.filter(activity => 
        activity.activityName !== 'Walk' && 
        activity.activityName !== 'Transport' &&
        activity.calories > 50
      );
      
      return workouts;
    } catch (error) {
      console.error('Error fetching workout data:', error);
      throw error;
    }
  }

  /**
   * Get weekly workout count
   * @returns {Promise<number>} Number of workouts in the past week
   */
  async getWeeklyWorkoutCount() {
    try {
      const workouts = await this.getWorkoutData('today', 1, 'w');
      return workouts.length;
    } catch (error) {
      console.error('Error fetching weekly workout count:', error);
      throw error;
    }
  }

  /**
   * Get average sleep hours for the past week
   * @returns {Promise<number>} Average sleep hours
   */
  async getAverageSleepHours() {
    try {
      const client = await this.getApiClient();
      const today = new Date();
      const oneWeekAgo = new Date(today);
      oneWeekAgo.setDate(today.getDate() - 7);
      
      const todayStr = today.toISOString().split('T')[0];
      const oneWeekAgoStr = oneWeekAgo.toISOString().split('T')[0];
      
      const response = await client.get(`/user/-/sleep/date/${oneWeekAgoStr}/${todayStr}.json`);
      
      if (!response.data.sleep || response.data.sleep.length === 0) {
        return 0;
      }
      
      const totalMinutes = response.data.sleep.reduce((total, sleep) => {
        return total + sleep.minutesAsleep;
      }, 0);
      
      const daysWithData = new Set(
        response.data.sleep.map(sleep => sleep.dateOfSleep)
      ).size;
      
      return daysWithData > 0 ? (totalMinutes / daysWithData) / 60 : 0;
    } catch (error) {
      console.error('Error fetching average sleep hours:', error);
      throw error;
    }
  }

  /**
   * Get average resting heart rate
   * @returns {Promise<number>} Average resting heart rate
   */
  async getAverageRestingHeartRate() {
    try {
      const client = await this.getApiClient();
      const today = new Date();
      const oneWeekAgo = new Date(today);
      oneWeekAgo.setDate(today.getDate() - 7);
      
      const todayStr = today.toISOString().split('T')[0];
      const oneWeekAgoStr = oneWeekAgo.toISOString().split('T')[0];
      
      const response = await client.get(`/user/-/activities/heart/date/${oneWeekAgoStr}/${todayStr}.json`);
      
      if (!response.data['activities-heart'] || response.data['activities-heart'].length === 0) {
        return 0;
      }
      
      const validEntries = response.data['activities-heart'].filter(
        entry => entry.value && entry.value.restingHeartRate
      );
      
      if (validEntries.length === 0) {
        return 0;
      }
      
      const totalRestingHR = validEntries.reduce((total, entry) => {
        return total + entry.value.restingHeartRate;
      }, 0);
      
      return Math.round(totalRestingHR / validEntries.length);
    } catch (error) {
      console.error('Error fetching average resting heart rate:', error);
      throw error;
    }
  }

  /**
   * Get all fitness data needed for the HealthChain platform
   * @returns {Promise<Object>} Consolidated fitness data
   */
  async getHealthChainFitnessData() {
    try {
      const [steps, workouts, sleepHours, heartRate] = await Promise.all([
        this.getStepCount(),
        this.getWeeklyWorkoutCount(),
        this.getAverageSleepHours(),
        this.getAverageRestingHeartRate()
      ]);
      
      return {
        dailySteps: steps,
        weeklyWorkouts: workouts,
        sleepHours: Math.round(sleepHours * 10) / 10, // Round to 1 decimal place
        heartRate,
        timestamp: Date.now()
      };
    } catch (error) {
      console.error('Error fetching consolidated fitness data:', error);
      throw error;
    }
  }

  /**
   * Submit fitness data to the blockchain
   * @param {Object} fitnessData - The fitness data to submit
   * @param {Object} web3Context - The Web3 context
   * @param {Object} contractsContext - The Contracts context with contract instances
   * @returns {Promise<Object>} Transaction receipt
   */
  async submitFitnessDataToBlockchain(fitnessData, web3Context, contractsContext) {
    try {
      if (!contractsContext || !contractsContext.contracts || !contractsContext.contracts.fitnessOracle) {
        throw new Error('Contracts context or FitnessOracle contract not available');
      }
      
      const { fitnessOracle } = contractsContext.contracts;
      const { account } = web3Context;
      
      if (!account) {
        throw new Error('No connected wallet account');
      }
      
      // Create a unique device ID based on Fitbit user ID
      const fitbitUserId = this.getStoredTokens().user_id;
      const deviceId = `fitbit-${fitbitUserId}`;
      
      // Register device if not already registered
      // Note: In a real implementation, you would check if the device is already registered
      const deviceType = 'fitbit';
      const ownershipProof = '0x'; // This would be a real proof in production
      
      // Submit the fitness data
      const tx = await fitnessOracle.submitFitnessData(
        account,
        fitnessData.dailySteps,
        fitnessData.weeklyWorkouts,
        fitnessData.sleepHours,
        fitnessData.heartRate,
        deviceId,
        { from: account }
      );
      
      return tx;
    } catch (error) {
      console.error('Error submitting fitness data to blockchain:', error);
      throw error;
    }
  }
}

export default new FitbitService();