import React, { createContext, useContext, useState, useEffect } from 'react';
import { useRabby } from './Web3ModalContext';
import * as blockchainService from '../services/blockchainService';

const ContractsContext = createContext();

export const useContracts = () => {
  const context = useContext(ContractsContext);
  if (!context) {
    throw new Error('useContracts must be used within a ContractsProvider');
  }
  return context;
};

// Wellness Points Thresholds (from smart contract)
const WELLNESS_THRESHOLDS = {
  // Points awarded per activity
  POINTS_PER_10K_STEPS: 10,
  POINTS_PER_WORKOUT: 14, // Updated: max 14 points for 7+ workouts (multiples of 2)
  POINTS_PER_GOOD_SLEEP: 15,
  
  // Discount thresholds
  PREMIUM_DISCOUNT_COST: 100, // Points needed to redeem discount
  MAX_DISCOUNT_PERCENTAGE: 5, // Maximum discount percentage
  DISCOUNT_VALIDITY_DAYS: 30, // Days discount is valid
  
  // Fitness thresholds for discount calculation
  STEPS_TIER_1: 10000, // 5% premium adjustment
  STEPS_TIER_2: 15000, // 10% premium adjustment
  HEALTHY_HEART_RATE_MIN: 60,
  HEALTHY_HEART_RATE_MAX: 100,
  HEALTHY_SLEEP_HOURS: 9, // Updated: 9+ hours for points
  
  // Premium adjustment tiers (based on wellness status)
  PREMIUM_ADJUSTMENT_TIERS: {
    INACTIVE: { adjustment: 0, label: 'Standard Premium' },
    BRONZE: { adjustment: -5, label: '5% Premium Reduction' },
    SILVER: { adjustment: -10, label: '10% Premium Reduction' },
    GOLD: { adjustment: -15, label: '15% Premium Reduction' },
    PLATINUM: { adjustment: -20, label: '20% Premium Reduction' }
  },
  
  // Base premium for calculation
  BASE_PREMIUM: 8300, // ₹8,300/month base (approximately $100 USD)
};

export const ContractsProvider = ({ children }) => {
  const { account, isConnected, signer } = useRabby();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  // Initialize services when wallet is connected
  useEffect(() => {
    if (isConnected && account) {
      console.log('Contracts context initialized with account:', account);
    }
  }, [isConnected, account]);

  // Get contract addresses based on Quorum network
  const getContractAddressesForNetwork = (chainId) => {
    // Default to environment variables (Quorum addresses)
    const defaultAddresses = {
      healthChain: import.meta.env.VITE_HEALTHCHAIN_ADDRESS || '',
      fitnessOracle: import.meta.env.VITE_FITNESSORACLE_ADDRESS || '',
      wellnessRewards: import.meta.env.VITE_WELLNESSREWARDS_ADDRESS || '',
      healthDataRegistry: import.meta.env.VITE_HEALTHDATAREGISTRY_ADDRESS || ''
    };

    // All networks use the same Quorum configuration
    return defaultAddresses;
  };

  // Calculate premium adjustment tier based on fitness data
  const calculatePremiumAdjustment = (fitness) => {
    let tier = 'INACTIVE';
    let totalScore = 0;
    
    // Score based on steps
    if (fitness.steps >= WELLNESS_THRESHOLDS.STEPS_TIER_2) {
      totalScore += 3; // Platinum candidate
    } else if (fitness.steps >= WELLNESS_THRESHOLDS.STEPS_TIER_1) {
      totalScore += 2; // Gold candidate
    }
    
    // Score based on workouts
    if (fitness.workouts >= 5) {
      totalScore += 3;
    } else if (fitness.workouts >= 3) {
      totalScore += 2;
    } else if (fitness.workouts >= 1) {
      totalScore += 1;
    }
    
    // Score based on sleep
    if (fitness.sleepHours >= WELLNESS_THRESHOLDS.HEALTHY_SLEEP_HOURS) {
      totalScore += 2;
    }
    
    // Determine tier based on total score
    if (totalScore >= 7) {
      tier = 'PLATINUM';
    } else if (totalScore >= 5) {
      tier = 'GOLD';
    } else if (totalScore >= 3) {
      tier = 'SILVER';
    } else if (totalScore >= 1) {
      tier = 'BRONZE';
    }
    
    const tierData = WELLNESS_THRESHOLDS.PREMIUM_ADJUSTMENT_TIERS[tier];
    const adjustedPremium = WELLNESS_THRESHOLDS.BASE_PREMIUM + (WELLNESS_THRESHOLDS.BASE_PREMIUM * tierData.adjustment / 100);
    
    return {
      tier,
      adjustment: tierData.adjustment,
      label: tierData.label,
      basePremium: WELLNESS_THRESHOLDS.BASE_PREMIUM,
      adjustedPremium: Math.round(adjustedPremium * 100) / 100,
      monthlySavings: Math.round((WELLNESS_THRESHOLDS.BASE_PREMIUM - adjustedPremium) * 100) / 100,
      annualSavings: Math.round((WELLNESS_THRESHOLDS.BASE_PREMIUM - adjustedPremium) * 12 * 100) / 100,
    };
  };
  const getWellnessPoints = async (userId) => {
    console.log('=== getWellnessPoints Debug ===');
    console.log('account:', account);
    console.log('userId:', userId);
    
    if (!account) {
      throw new Error('Wallet account not connected');
    }

    try {
      // Call backend API to get wellness metrics from smart contract
      const result = await blockchainService.getWellnessMetrics(userId);
      console.log('getWellnessPoints result:', result);
      
      return {
        success: true,
        points: {
          currentBalance: result.current_balance || 0,
          totalEarned: result.total_earned || 0,
        }
      };
    } catch (error) {
      console.error('Error getting wellness points:', error);
      throw error;
    }
  };

  const redeemDiscount = async (userId) => {
    if (!account) {
      throw new Error('Wallet not connected');
    }

    if (!signer) {
      throw new Error('Wallet signer not available');
    }

    try {
      // Create message to sign (this will trigger Rabby wallet popup)
      const message = JSON.stringify({
        action: 'REDEEM_DISCOUNT',
        userId: userId,
        points: 100,
        timestamp: Date.now(),
      });

      console.log('Requesting signature from wallet for discount redemption...');
      
      // This triggers the Rabby wallet popup!
      const signature = await signer.signMessage(message);
      
      console.log('✓ User signed the message:', signature.substring(0, 20) + '...');

      // Call REST API to redeem discount (deducts 100 points)
      const result = await blockchainService.redeemDiscount(userId, signature);
      return result;
    } catch (error) {
      if (error.code === 4001 || error.code === 'ACTION_REJECTED') {
        throw new Error('Transaction rejected by user');
      }
      console.error('Error redeeming discount:', error);
      throw error;
    }
  };

  const submitClaim = async (userId, claimData) => {
    if (!account) {
      throw new Error('Wallet not connected');
    }

    try {
      console.log('=== submitClaim Debug ===');
      console.log('account:', account);
      console.log('userId:', userId);
      
      // Get user's policies using wallet address as holder ID
      // Policies are now created with holder_id = wallet address (auto-populated)
      console.log('Fetching policies for holder:', account);
      const response = await blockchainService.getPoliciesByHolder(account);
      
      console.log('getPoliciesByHolder response:', response);
      
      // Response structure: { policies: [...], total: N }
      const policies = response.policies || [];
      
      console.log('Extracted policies array:', policies);
      console.log('Number of policies:', policies.length);
      
      if (!policies || policies.length === 0) {
        throw new Error('No active policies found. Please create a policy first using the Policy Management section.');
      }
      
      // Use the first active policy
      const policyId = policies[0].id;
      console.log('Using policy ID:', policyId);
      console.log('Policy holder_id:', policies[0].holder_id);
      
      // Call REST API to submit claim
      return await blockchainService.submitClaim(
        account,
        policyId,
        claimData.claimAmount,
        claimData.description
      );
    } catch (error) {
      console.error('Error submitting claim:', error);
      throw error;
    }
  };

  const getActiveDiscounts = async (userId) => {
    if (!account) {
      throw new Error('Wallet not connected');
    }

    try {
      // Return mock data for now
      return [];
    } catch (error) {
      console.error('Error getting active discounts:', error);
      throw error;
    }
  };

  const getClaims = async (userId) => {
    if (!account) {
      throw new Error('Wallet not connected');
    }

    try {
      // Get all claims and all policies
      const [claimsResult, policiesResult] = await Promise.all([
        blockchainService.getAllClaims(),
        blockchainService.getPoliciesByHolder(account)
      ]);
      
      // Get policy IDs for current user
      const userPolicyIds = (policiesResult.policies || []).map(p => p.id);
      
      // Filter claims that belong to user's policies
      const userClaims = (claimsResult.claims || []).filter(claim => 
        userPolicyIds.includes(claim.policy_id)
      );
      
      console.log('User policies:', userPolicyIds);
      console.log('Filtered claims:', userClaims);
      
      return {
        success: true,
        claims: userClaims
      };
    } catch (error) {
      console.error('Error getting claims:', error);
      throw error;
    }
  };

  const awardWellnessPoints = async (userId, fitnessData) => {
    if (!account) {
      throw new Error('Wallet not connected');
    }

    if (!signer) {
      throw new Error('Wallet signer not available');
    }

    try {
      // Create message to sign (this will trigger Rabby wallet popup)
      const message = JSON.stringify({
        action: 'AWARD_WELLNESS_POINTS',
        userId: userId,
        steps: fitnessData.dailySteps,
        workouts: fitnessData.weeklyWorkouts,
        sleepHours: fitnessData.sleepHours,
        timestamp: Date.now(),
      });

      console.log('Requesting signature from wallet...');
      
      // This triggers the Rabby wallet popup!
      const signature = await signer.signMessage(message);
      
      console.log('✓ User signed the message:', signature.substring(0, 20) + '...');

      // Calculate heart rate from workouts for tiered points system
      // Backend uses tiered system: 1=5pts, 2=10pts, 3=15pts, 4=20pts, 5+=25pts
      // We send heart_rate = workouts * 20 so backend can estimate workouts
      const estimatedHeartRate = fitnessData.weeklyWorkouts * 20;

      // Call REST API with signature
      return await blockchainService.submitFitnessData(
        account,
        userId,
        fitnessData.dailySteps,
        estimatedHeartRate, // Calculate from workouts
        fitnessData.sleepHours,
        signature // Pass user's signature to backend
      );
    } catch (error) {
      if (error.code === 4001 || error.code === 'ACTION_REJECTED') {
        throw new Error('Transaction rejected by user');
      }
      console.error('Error awarding wellness points:', error);
      throw error;
    }
  };

  // Health data registry helpers
  const requireRegistryService = () => {
    if (!account) {
      throw new Error('Wallet not connected');
    }
  };

  const grantHealthDataConsent = async ({ insurerAddress, recordId, expiryDays = 30, scope = 'underwrite' }) => {
    requireRegistryService();
    // Placeholder for future implementation
    return { success: true };
  };

  const revokeHealthDataConsent = async ({ insurerAddress, recordId }) => {
    requireRegistryService();
    // Placeholder for future implementation
    return { success: true };
  };

  const checkHealthDataConsent = async ({ patientAddress, insurerAddress, recordId }) => {
    requireRegistryService();
    // Placeholder for future implementation
    return { success: true, allowed: true };
  };

  const getHealthRecordMetadata = async (recordId) => {
    requireRegistryService();
    // Placeholder for future implementation
    return { success: true };
  };

  // Expose context to window for testing purposes
  useEffect(() => {
    if (typeof window !== 'undefined') {
      window.contractsContext = {
        getWellnessPoints,
        redeemDiscount,
        submitClaim,
        getActiveDiscounts,
        getClaims,
        awardWellnessPoints,
        grantHealthDataConsent,
        revokeHealthDataConsent,
        checkHealthDataConsent,
        getHealthRecordMetadata
      };
    }
  }, [
    getWellnessPoints,
    redeemDiscount,
    submitClaim,
    getActiveDiscounts,
    getClaims,
    awardWellnessPoints,
    grantHealthDataConsent,
    revokeHealthDataConsent,
    checkHealthDataConsent,
    getHealthRecordMetadata
  ]);

  const value = {
    isLoading,
    error,
    setError,
    // REST API functions
    getWellnessPoints,
    redeemDiscount,
    submitClaim,
    getActiveDiscounts,
    getClaims,
    awardWellnessPoints,
    grantHealthDataConsent,
    revokeHealthDataConsent,
    checkHealthDataConsent,
    getHealthRecordMetadata,
    // Wellness thresholds and calculations
    WELLNESS_THRESHOLDS,
    calculatePremiumAdjustment,
  };

  return (
    <ContractsContext.Provider value={value}>
      {children}
    </ContractsContext.Provider>
  );
};