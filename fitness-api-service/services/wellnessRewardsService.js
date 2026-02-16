const { ethers } = require('ethers');
const mockFitnessData = require('./mockFitnessData');

class WellnessRewardsService {
  constructor() {
    // Mock blockchain connection for development
    this.provider = null;
    this.contract = null;
    this.isConnected = false;
    
    // In-memory storage for development (replace with actual blockchain calls in production)
    this.userPoints = new Map();
    this.userDiscounts = new Map();
    this.userClaims = new Map();
    this.discountCounter = 1;
    this.claimCounter = 1;
    
    this.initializeMockData();
  }

  // Initialize mock data for testing
  initializeMockData() {
    // Initialize points for test users with higher balances for testing
    this.userPoints.set('google-fit-user-1', {
      totalEarned: 350,
      totalSpent: 100,
      currentBalance: 250,
      lastUpdateTimestamp: Date.now()
    });
    
    this.userPoints.set('google-fit-user-2', {
      totalEarned: 280,
      totalSpent: 0,
      currentBalance: 280,
      lastUpdateTimestamp: Date.now()
    });

    // Initialize some sample discounts and claims
    this.userDiscounts.set('google-fit-user-1', [
      {
        id: 1,
        user: 'google-fit-user-1',
        discountPercentage: 5,
        pointsSpent: 100,
        redemptionDate: Date.now() - 86400000, // 1 day ago
        expiryDate: Date.now() + (29 * 24 * 60 * 60 * 1000), // 29 days from now
        isActive: true,
        isUsed: false,
        claimId: 0
      }
    ]);

    this.userClaims.set('google-fit-user-1', []);
    this.userClaims.set('google-fit-user-2', []);
  }

  // Award wellness points based on fitness data
  async awardWellnessPoints(userId, fitnessData) {
    try {
      let pointsEarned = 0;
      const reasons = [];

      // Points for steps (10 points for 10k+ steps)
      if (fitnessData.dailySteps >= 10000) {
        pointsEarned += 10;
        reasons.push(`10 points for ${fitnessData.dailySteps} daily steps`);
      }

      // Points for workouts (5 points per workout, max 15 points)
      const workoutPoints = Math.min(fitnessData.weeklyWorkouts * 5, 15);
      pointsEarned += workoutPoints;
      if (workoutPoints > 0) {
        reasons.push(`${workoutPoints} points for ${fitnessData.weeklyWorkouts} weekly workouts`);
      }

      // Points for good sleep (3 points for 7+ hours)
      if (fitnessData.sleepHours >= 7) {
        pointsEarned += 3;
        reasons.push(`3 points for ${fitnessData.sleepHours} hours of sleep`);
      }

      if (pointsEarned > 0) {
        const currentPoints = this.userPoints.get(userId) || {
          totalEarned: 0,
          totalSpent: 0,
          currentBalance: 0,
          lastUpdateTimestamp: 0
        };

        currentPoints.totalEarned += pointsEarned;
        currentPoints.currentBalance += pointsEarned;
        currentPoints.lastUpdateTimestamp = Date.now();

        this.userPoints.set(userId, currentPoints);

        return {
          success: true,
          pointsEarned,
          reasons,
          newBalance: currentPoints.currentBalance,
          totalEarned: currentPoints.totalEarned
        };
      }

      return {
        success: true,
        pointsEarned: 0,
        reasons: ['No points earned for current activity levels'],
        newBalance: this.userPoints.get(userId)?.currentBalance || 0
      };

    } catch (error) {
      console.error('Error awarding wellness points:', error);
      return {
        success: false,
        error: 'Failed to award wellness points'
      };
    }
  }

  // Redeem premium discount
  async redeemPremiumDiscount(userId) {
    try {
      const userPoints = this.userPoints.get(userId);
      
      if (!userPoints || userPoints.currentBalance < 100) {
        return {
          success: false,
          error: 'Insufficient wellness points. Need 100 points for 5% premium discount.'
        };
      }

      // Check if user already has 3 or more active discounts
      const existingDiscounts = this.userDiscounts.get(userId) || [];
      const activeDiscounts = existingDiscounts.filter(discount => 
        discount.isActive && discount.expiryDate > Date.now()
      );
      
      if (activeDiscounts.length >= 3) {
        return {
          success: false,
          error: 'Maximum of 3 active discounts allowed. Please wait for current discounts to expire.'
        };
      }

      // Deduct points
      userPoints.currentBalance -= 100;
      userPoints.totalSpent += 100;
      this.userPoints.set(userId, userPoints);

      // Create discount
      const discountId = this.discountCounter++;
      const discount = {
        id: discountId,
        user: userId,
        discountPercentage: 5,
        pointsSpent: 100,
        redemptionDate: Date.now(),
        expiryDate: Date.now() + (30 * 24 * 60 * 60 * 1000), // 30 days
        isActive: true,
        isUsed: false,
        claimId: 0
      };

      const userDiscounts = this.userDiscounts.get(userId) || [];
      userDiscounts.push(discount);
      this.userDiscounts.set(userId, userDiscounts);

      return {
        success: true,
        discountId,
        discount,
        newBalance: userPoints.currentBalance,
        message: '5% premium discount successfully redeemed!'
      };

    } catch (error) {
      console.error('Error redeeming premium discount:', error);
      return {
        success: false,
        error: 'Failed to redeem premium discount'
      };
    }
  }

  // Submit insurance claim with optional discount
  async submitInsuranceClaim(userId, claimAmount, description, discountId = null) {
    try {
      let finalAmount = claimAmount;
      let discountApplied = 0;
      let discountUsed = null;

      // Apply discount if provided
      if (discountId) {
        const userDiscounts = this.userDiscounts.get(userId) || [];
        const discount = userDiscounts.find(d => d.id === discountId);

        if (!discount) {
          return {
            success: false,
            error: 'Discount not found'
          };
        }

        if (discount.isUsed) {
          return {
            success: false,
            error: 'Discount already used'
          };
        }

        if (Date.now() > discount.expiryDate) {
          return {
            success: false,
            error: 'Discount expired'
          };
        }

        // Calculate discount
        discountApplied = Math.round((claimAmount * discount.discountPercentage) / 100);
        finalAmount = claimAmount - discountApplied;

        // Mark discount as used
        discount.isUsed = true;
        discount.claimId = this.claimCounter;
        discountUsed = discount;
      }

      // Create claim
      const claimId = this.claimCounter++;
      const claim = {
        id: claimId,
        claimant: userId,
        originalAmount: claimAmount,
        discountApplied,
        finalAmount,
        discountId: discountId || 0,
        claimDate: Date.now(),
        status: 'Pending',
        description
      };

      const userClaims = this.userClaims.get(userId) || [];
      userClaims.push(claim);
      this.userClaims.set(userId, userClaims);

      return {
        success: true,
        claimId,
        claim,
        discountUsed,
        savings: discountApplied,
        message: `Insurance claim submitted successfully. ${discountApplied > 0 ? `You saved $${discountApplied} with your wellness discount!` : ''}`
      };

    } catch (error) {
      console.error('Error submitting insurance claim:', error);
      return {
        success: false,
        error: 'Failed to submit insurance claim'
      };
    }
  }

  // Get user wellness points
  async getUserWellnessPoints(userId) {
    try {
      const points = this.userPoints.get(userId) || {
        totalEarned: 0,
        totalSpent: 0,
        currentBalance: 0,
        lastUpdateTimestamp: 0
      };

      return {
        success: true,
        points
      };
    } catch (error) {
      console.error('Error getting user wellness points:', error);
      return {
        success: false,
        error: 'Failed to get wellness points'
      };
    }
  }

  // Get user active discounts
  async getUserActiveDiscounts(userId) {
    try {
      const userDiscounts = this.userDiscounts.get(userId) || [];
      const activeDiscounts = userDiscounts.filter(discount => 
        discount.isActive && 
        !discount.isUsed && 
        Date.now() <= discount.expiryDate
      );

      return {
        success: true,
        discounts: activeDiscounts
      };
    } catch (error) {
      console.error('Error getting user active discounts:', error);
      return {
        success: false,
        error: 'Failed to get active discounts'
      };
    }
  }

  // Get user claims
  async getUserClaims(userId) {
    try {
      const claims = this.userClaims.get(userId) || [];
      
      return {
        success: true,
        claims
      };
    } catch (error) {
      console.error('Error getting user claims:', error);
      return {
        success: false,
        error: 'Failed to get user claims'
      };
    }
  }

  // Update claim status (for insurers)
  async updateClaimStatus(claimId, status) {
    try {
      // Find the claim across all users
      for (const [userId, claims] of this.userClaims.entries()) {
        const claim = claims.find(c => c.id === claimId);
        if (claim) {
          claim.status = status;
          return {
            success: true,
            claim,
            message: `Claim ${claimId} status updated to ${status}`
          };
        }
      }

      return {
        success: false,
        error: 'Claim not found'
      };
    } catch (error) {
      console.error('Error updating claim status:', error);
      return {
        success: false,
        error: 'Failed to update claim status'
      };
    }
  }

  // Get all claims (for insurers)
  async getAllClaims() {
    try {
      const allClaims = [];
      
      for (const [userId, claims] of this.userClaims.entries()) {
        allClaims.push(...claims);
      }

      return {
        success: true,
        claims: allClaims.sort((a, b) => b.claimDate - a.claimDate)
      };
    } catch (error) {
      console.error('Error getting all claims:', error);
      return {
        success: false,
        error: 'Failed to get all claims'
      };
    }
  }

  // Calculate and award daily points based on fitness data
  async calculateDailyPoints(userId) {
    try {
      const fitnessData = mockFitnessData.generateFitnessData(userId);
      const pointsResult = await this.awardWellnessPoints(userId, fitnessData);
      
      return {
        success: true,
        fitnessData,
        pointsResult
      };
    } catch (error) {
      console.error('Error calculating daily points:', error);
      return {
        success: false,
        error: 'Failed to calculate daily points'
      };
    }
  }
}

module.exports = new WellnessRewardsService();
