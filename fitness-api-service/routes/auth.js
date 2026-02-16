const express = require('express');
const router = express.Router();
const authService = require('../services/authService');

// Login with user name
router.post('/login', async (req, res) => {
  try {
    const { name, password } = req.body;

    if (!name) {
      return res.status(400).json({
        success: false,
        error: 'Name is required',
        availableUsers: authService.getAvailableUserNames()
      });
    }

    const authResult = authService.authenticateByName(name, password);
    
    if (authResult.success) {
      res.json(authResult);
    } else {
      res.status(401).json(authResult);
    }

  } catch (error) {
    console.error('Login error:', error);
    res.status(500).json({
      success: false,
      error: 'Login failed'
    });
  }
});

// Login with user ID (alternative method)
router.post('/login-by-id', async (req, res) => {
  try {
    const { userId } = req.body;

    if (!userId) {
      return res.status(400).json({
        success: false,
        error: 'User ID is required'
      });
    }

    const authResult = authService.authenticateById(userId);
    
    if (authResult.success) {
      res.json(authResult);
    } else {
      res.status(401).json(authResult);
    }

  } catch (error) {
    console.error('Login by ID error:', error);
    res.status(500).json({
      success: false,
      error: 'Login failed'
    });
  }
});

// Get available users for login
router.get('/users', (req, res) => {
  try {
    const users = authService.getAvailableUserNames();
    
    res.json({
      success: true,
      message: 'Available users for login',
      users
    });
  } catch (error) {
    console.error('Get users error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to get users'
    });
  }
});

// Verify token
router.post('/verify', (req, res) => {
  try {
    const { token } = req.body;

    if (!token) {
      return res.status(400).json({
        success: false,
        error: 'Token is required'
      });
    }

    const verification = authService.verifyToken(token);
    
    if (verification.success) {
      // Get fresh user data
      const authResult = authService.authenticateById(verification.user.userId);
      res.json({
        success: true,
        message: 'Token is valid',
        user: verification.user,
        freshData: authResult.success ? authResult.currentFitnessData : null
      });
    } else {
      res.status(401).json(verification);
    }

  } catch (error) {
    console.error('Token verification error:', error);
    res.status(500).json({
      success: false,
      error: 'Token verification failed'
    });
  }
});

// Logout (client-side token removal, but we can log it)
router.post('/logout', (req, res) => {
  try {
    // In a real app, you might want to blacklist the token
    res.json({
      success: true,
      message: 'Logged out successfully'
    });
  } catch (error) {
    console.error('Logout error:', error);
    res.status(500).json({
      success: false,
      error: 'Logout failed'
    });
  }
});

// Protected route example - get current user profile
router.get('/profile', authService.authenticateToken, (req, res) => {
  try {
    const authResult = authService.authenticateById(req.user.userId);
    
    if (authResult.success) {
      res.json({
        success: true,
        user: authResult.user,
        currentFitnessData: authResult.currentFitnessData
      });
    } else {
      res.status(404).json(authResult);
    }

  } catch (error) {
    console.error('Profile fetch error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to fetch profile'
    });
  }
});

module.exports = router;
