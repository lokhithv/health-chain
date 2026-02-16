const express = require('express');
const router = express.Router();
const mockFitnessData = require('../services/mockFitnessData');

// Mock Google Fit API - No external dependencies required

// Mock OAuth flow initiation
router.get('/auth', (req, res) => {
  const userId = req.query.userId || 'google-fit-user-1';
  
  res.json({
    authUrl: `mock://google-fit-auth?userId=${userId}`,
    message: 'Mock Google Fit authentication - no real OAuth required',
    availableTestUsers: mockFitnessData.getTestUsers().map(user => ({
      id: user.id,
      name: user.name,
      profile: user.profile
    }))
  });
});

// Mock OAuth callback handler
router.post('/callback', async (req, res) => {
  try {
    const { userId } = req.body;
    const authResult = mockFitnessData.authenticateUser(userId || 'google-fit-user-1');
    
    if (authResult.success) {
      res.json({
        success: true,
        message: 'Mock Google Fit connected successfully',
        userId: authResult.userId,
        mockToken: authResult.accessToken
      });
    } else {
      res.status(400).json(authResult);
    }
  } catch (error) {
    console.error('Mock Google Fit auth error:', error);
    res.status(400).json({
      success: false,
      error: 'Failed to authenticate with mock Google Fit'
    });
  }
});

// Get mock fitness data
router.get('/data/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const { date } = req.query;
    
    const fitnessData = mockFitnessData.generateFitnessData(userId, date);
    
    // Automatically award wellness points based on fitness data
    const wellnessRewardsService = require('../services/wellnessRewardsService');
    const pointsResult = await wellnessRewardsService.awardWellnessPoints(userId, {
      dailySteps: fitnessData.dailySteps,
      weeklyWorkouts: fitnessData.weeklyWorkouts,
      sleepHours: fitnessData.sleepHours
    });
    
    res.json({
      success: true,
      data: {
        ...fitnessData,
        source: 'mock_google_fit'
      },
      pointsAwarded: pointsResult
    });

  } catch (error) {
    console.error('Mock Google Fit data error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Get weekly mock data
router.get('/weekly/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const weeklyData = mockFitnessData.generateWeeklyData(userId);
    
    res.json({
      success: true,
      data: {
        ...weeklyData,
        source: 'mock_google_fit'
      }
    });
  } catch (error) {
    console.error('Mock Google Fit weekly data error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch mock weekly data'
    });
  }
});

// Get health insights
router.get('/insights/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const insights = mockFitnessData.generateHealthInsights(userId);
    
    res.json({
      success: true,
      data: {
        ...insights,
        source: 'mock_google_fit'
      }
    });
  } catch (error) {
    console.error('Mock Google Fit insights error:', error);
    res.status(500).json({
      success: false,
      error: error.message || 'Failed to generate health insights'
    });
  }
});

// Sync mock data to blockchain
router.post('/sync-blockchain/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    
    // Get latest mock fitness data
    const fitnessData = mockFitnessData.generateFitnessData(userId);
    
    // Call blockchain service to update smart contract
    const blockchainService = require('../services/blockchainService');
    const result = await blockchainService.updateFitnessData(userId, fitnessData);
    
    res.json({
      success: true,
      message: 'Mock fitness data synced to blockchain',
      transactionHash: result.transactionHash,
      data: fitnessData
    });
    
  } catch (error) {
    console.error('Mock blockchain sync error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to sync mock data to blockchain'
    });
  }
});

module.exports = router;
