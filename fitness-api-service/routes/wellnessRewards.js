const express = require('express');
const router = express.Router();
const wellnessRewardsService = require('../services/wellnessRewardsService');
const authService = require('../services/authService');

// Get user's wellness points summary
router.get('/points/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const result = await wellnessRewardsService.getUserWellnessPoints(userId);
    
    if (result.success) {
      res.json({
        success: true,
        data: result.points
      });
    } else {
      res.status(500).json(result);
    }
  } catch (error) {
    console.error('Get wellness points error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get wellness points'
    });
  }
});

// Calculate and award daily points
router.post('/calculate-points/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const result = await wellnessRewardsService.calculateDailyPoints(userId);
    
    if (result.success) {
      res.json({
        success: true,
        message: 'Daily points calculated successfully',
        data: {
          fitnessData: result.fitnessData,
          pointsAwarded: result.pointsResult
        }
      });
    } else {
      res.status(500).json(result);
    }
  } catch (error) {
    console.error('Calculate points error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to calculate daily points'
    });
  }
});

// Redeem premium discount
router.post('/redeem-discount/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const result = await wellnessRewardsService.redeemPremiumDiscount(userId);
    
    if (result.success) {
      res.json({
        success: true,
        message: result.message,
        data: {
          discountId: result.discountId,
          discount: result.discount,
          newBalance: result.newBalance
        }
      });
    } else {
      res.status(400).json(result);
    }
  } catch (error) {
    console.error('Redeem discount error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to redeem discount'
    });
  }
});

// Get user's active discounts
router.get('/discounts/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const result = await wellnessRewardsService.getUserActiveDiscounts(userId);
    
    if (result.success) {
      res.json({
        success: true,
        data: result.discounts
      });
    } else {
      res.status(500).json(result);
    }
  } catch (error) {
    console.error('Get discounts error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get discounts'
    });
  }
});

// Submit insurance claim
router.post('/submit-claim/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const { claimAmount, description, discountId } = req.body;

    if (!claimAmount || claimAmount <= 0) {
      return res.status(400).json({
        success: false,
        error: 'Valid claim amount is required'
      });
    }

    if (!description) {
      return res.status(400).json({
        success: false,
        error: 'Claim description is required'
      });
    }

    const result = await wellnessRewardsService.submitInsuranceClaim(
      userId, 
      parseFloat(claimAmount), 
      description, 
      discountId ? parseInt(discountId) : null
    );
    
    if (result.success) {
      res.json({
        success: true,
        message: result.message,
        data: {
          claimId: result.claimId,
          claim: result.claim,
          discountUsed: result.discountUsed,
          savings: result.savings
        }
      });
    } else {
      res.status(400).json(result);
    }
  } catch (error) {
    console.error('Submit claim error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to submit insurance claim'
    });
  }
});

// Get user's insurance claims
router.get('/claims/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    const result = await wellnessRewardsService.getUserClaims(userId);
    
    if (result.success) {
      res.json({
        success: true,
        data: result.claims
      });
    } else {
      res.status(500).json(result);
    }
  } catch (error) {
    console.error('Get claims error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get claims'
    });
  }
});

// Update claim status (for insurers)
router.put('/claims/:claimId/status', async (req, res) => {
  try {
    const { claimId } = req.params;
    const { status } = req.body;

    const validStatuses = ['Pending', 'Approved', 'Rejected', 'Paid'];
    if (!validStatuses.includes(status)) {
      return res.status(400).json({
        success: false,
        error: 'Invalid status. Must be one of: ' + validStatuses.join(', ')
      });
    }

    const result = await wellnessRewardsService.updateClaimStatus(
      parseInt(claimId), 
      status
    );
    
    if (result.success) {
      res.json({
        success: true,
        message: result.message,
        data: result.claim
      });
    } else {
      res.status(404).json(result);
    }
  } catch (error) {
    console.error('Update claim status error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to update claim status'
    });
  }
});

// Get all claims (for insurers)
router.get('/all-claims', async (req, res) => {
  try {
    const result = await wellnessRewardsService.getAllClaims();
    
    if (result.success) {
      res.json({
        success: true,
        data: result.claims
      });
    } else {
      res.status(500).json(result);
    }
  } catch (error) {
    console.error('Get all claims error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get all claims'
    });
  }
});

// Get wellness dashboard summary
router.get('/dashboard/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    console.log('=== BACKEND DASHBOARD REQUEST ===');
    console.log('Dashboard requested for userId:', userId);
    
    // Note: Daily points should be calculated by a scheduled job, not on every dashboard request
    
    // Get all user data
    const [pointsResult, discountsResult, claimsResult] = await Promise.all([
      wellnessRewardsService.getUserWellnessPoints(userId),
      wellnessRewardsService.getUserActiveDiscounts(userId),
      wellnessRewardsService.getUserClaims(userId)
    ]);

    if (pointsResult.success && discountsResult.success && claimsResult.success) {
      // Calculate summary statistics
      const totalSavings = claimsResult.claims.reduce((sum, claim) => sum + claim.discountApplied, 0);
      const activeClaims = claimsResult.claims.filter(claim => claim.status === 'Pending' || claim.status === 'Approved').length;
      
      res.json({
        success: true,
        data: {
          points: pointsResult.points,
          activeDiscounts: discountsResult.discounts,
          recentClaims: claimsResult.claims.slice(0, 5), // Last 5 claims
          summary: {
            totalPointsEarned: pointsResult.points.totalEarned,
            currentBalance: pointsResult.points.currentBalance,
            totalSavings,
            activeClaims,
            activeDiscounts: discountsResult.discounts.length
          }
        }
      });
    } else {
      res.status(500).json({
        success: false,
        error: 'Failed to get dashboard data'
      });
    }
  } catch (error) {
    console.error('Get dashboard error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get dashboard data'
    });
  }
});

// Initialize/Reset wellness data for testing
router.post('/initialize/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    console.log('=== BACKEND WELLNESS INIT ===');
    console.log('Received userId:', userId);
    
    // Award initial points based on fitness profile
    let initialPoints = 0;
    if (userId === 'google-fit-user-1') {
      initialPoints = 250; // John Doe - Active user
      console.log('Matched John Doe - awarding 250 points');
    } else if (userId === 'google-fit-user-2') {
      initialPoints = 180; // Jane Smith - Moderate user
      console.log('Matched Jane Smith - awarding 180 points');
    } else {
      console.log('No match found for userId:', userId);
    }
    
    // Reset and initialize points
    const wellnessRewardsService = require('../services/wellnessRewardsService');
    wellnessRewardsService.userPoints.set(userId, {
      totalEarned: initialPoints + 100,
      totalSpent: 100,
      currentBalance: initialPoints,
      lastUpdateTimestamp: Date.now()
    });
    
    // Add a sample discount for testing
    if (initialPoints >= 100) {
      wellnessRewardsService.userDiscounts.set(userId, [
        {
          id: Date.now(),
          user: userId,
          discountPercentage: 5,
          pointsSpent: 100,
          redemptionDate: Date.now() - 86400000, // 1 day ago
          expiryDate: Date.now() + (29 * 24 * 60 * 60 * 1000), // 29 days from now
          isActive: true,
          isUsed: false,
          claimId: 0
        }
      ]);
    }
    
    res.json({
      success: true,
      message: `Wellness data initialized for ${userId}`,
      data: {
        pointsBalance: initialPoints,
        totalEarned: initialPoints + 100,
        hasActiveDiscount: initialPoints >= 100
      }
    });
    
  } catch (error) {
    console.error('Initialize wellness data error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to initialize wellness data'
    });
  }
});

module.exports = router;
