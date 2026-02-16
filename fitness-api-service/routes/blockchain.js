const express = require('express');
const router = express.Router();
const blockchainService = require('../services/blockchainService');

// Get policy details
router.get('/policy/:policyId', async (req, res) => {
  try {
    const { policyId } = req.params;
    const result = await blockchainService.getPolicyDetails(policyId);
    
    res.json(result);
  } catch (error) {
    console.error('Policy fetch error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Create new policy
router.post('/policy', async (req, res) => {
  try {
    const { holderAddress, premium, coverage, duration } = req.body;
    
    if (!holderAddress || !premium || !coverage || !duration) {
      return res.status(400).json({
        success: false,
        error: 'Missing required fields: holderAddress, premium, coverage, duration'
      });
    }

    const result = await blockchainService.createPolicy(holderAddress, premium, coverage, duration);
    
    res.json(result);
  } catch (error) {
    console.error('Policy creation error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Submit claim
router.post('/claim', async (req, res) => {
  try {
    const { policyId, amount, description, evidenceHash } = req.body;
    
    if (!policyId || !amount || !description || !evidenceHash) {
      return res.status(400).json({
        success: false,
        error: 'Missing required fields: policyId, amount, description, evidenceHash'
      });
    }

    const result = await blockchainService.submitClaim(policyId, amount, description, evidenceHash);
    
    res.json(result);
  } catch (error) {
    console.error('Claim submission error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Get user wellness summary
router.get('/wellness/:userAddress', async (req, res) => {
  try {
    const { userAddress } = req.params;
    const result = await blockchainService.getUserWellnessSummary(userAddress);
    
    res.json(result);
  } catch (error) {
    console.error('Wellness summary error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Calculate premium discount
router.get('/discount/:userAddress', async (req, res) => {
  try {
    const { userAddress } = req.params;
    const result = await blockchainService.calculatePremiumDiscount(userAddress);
    
    res.json(result);
  } catch (error) {
    console.error('Discount calculation error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

// Update fitness data
router.post('/fitness-data', async (req, res) => {
  try {
    const { userId, fitnessData } = req.body;
    
    if (!userId || !fitnessData) {
      return res.status(400).json({
        success: false,
        error: 'Missing required fields: userId, fitnessData'
      });
    }

    const result = await blockchainService.updateFitnessData(userId, fitnessData);
    
    res.json(result);
  } catch (error) {
    console.error('Fitness data update error:', error);
    res.status(500).json({
      success: false,
      error: error.message
    });
  }
});

module.exports = router;
