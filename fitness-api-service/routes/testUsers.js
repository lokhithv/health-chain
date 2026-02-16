const express = require('express');
const router = express.Router();
const mockFitnessData = require('../services/mockFitnessData');

// Get all available test users
router.get('/', (req, res) => {
  try {
    const testUsers = mockFitnessData.getTestUsers();
    
    res.json({
      success: true,
      message: 'Available Google Fit test users for HealthChain platform',
      data: {
        totalUsers: testUsers.length,
        users: testUsers.map(user => ({
          id: user.id,
          name: user.name,
          profile: user.profile,
          fitnessLevel: user.fitnessLevel,
          description: getProfileDescription(user.profile)
        }))
      }
    });
  } catch (error) {
    console.error('Test users fetch error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch test users'
    });
  }
});

// Get specific test user profile
router.get('/:userId', (req, res) => {
  try {
    const { userId } = req.params;
    const user = mockFitnessData.getUserProfile(userId);
    
    if (!user) {
      return res.status(404).json({
        success: false,
        error: 'Test user not found'
      });
    }
    
    res.json({
      success: true,
      data: {
        ...user,
        description: getProfileDescription(user.profile),
        sampleData: mockFitnessData.generateFitnessData(userId)
      }
    });
  } catch (error) {
    console.error('Test user profile error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch test user profile'
    });
  }
});

// Get sample fitness data for a test user
router.get('/:userId/sample-data', (req, res) => {
  try {
    const { userId } = req.params;
    const { days = 7 } = req.query;
    
    const user = mockFitnessData.getUserProfile(userId);
    if (!user) {
      return res.status(404).json({
        success: false,
        error: 'Test user not found'
      });
    }
    
    const sampleData = [];
    const daysCount = Math.min(parseInt(days), 30); // Max 30 days
    
    for (let i = daysCount - 1; i >= 0; i--) {
      const date = new Date(Date.now() - i * 24 * 60 * 60 * 1000);
      const dayData = mockFitnessData.generateFitnessData(userId, date);
      sampleData.push(dayData);
    }
    
    res.json({
      success: true,
      data: {
        userId,
        userName: user.name,
        profile: user.profile,
        period: `${daysCount} days`,
        sampleData,
        insights: mockFitnessData.generateHealthInsights(userId)
      }
    });
  } catch (error) {
    console.error('Sample data generation error:', error);
    res.status(500).json({
      success: false,
      error: error.message || 'Failed to generate sample data'
    });
  }
});

// Helper function to get profile descriptions
function getProfileDescription(profile) {
  const descriptions = {
    'active': 'Regular exerciser with good fitness habits - 8000+ daily steps, consistent workouts',
    'moderate': 'Moderately active lifestyle - 6000+ daily steps, occasional workouts',
    'sedentary': 'Low activity levels - under 5000 daily steps, minimal exercise',
    'athlete': 'High-performance athlete - 12000+ daily steps, intensive training regimen',
    'recovering': 'Recovering from injury or health issue - building back fitness gradually'
  };
  
  return descriptions[profile] || 'Standard fitness profile';
}

module.exports = router;
