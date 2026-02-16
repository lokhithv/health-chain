const jwt = require('jsonwebtoken');
const mockFitnessData = require('./mockFitnessData');

class AuthService {
  constructor() {
    this.JWT_SECRET = process.env.JWT_SECRET || 'healthchain-secret-key';
    this.JWT_EXPIRES_IN = process.env.JWT_EXPIRES_IN || '24h';
  }

  // Authenticate user by name and return user data with token
  authenticateByName(name, password = null) {
    try {
      // Get all test users
      const testUsers = mockFitnessData.getTestUsers();
      
      // Find user by name (case-insensitive)
      const user = testUsers.find(u => 
        u.name.toLowerCase() === name.toLowerCase()
      );

      if (!user) {
        return {
          success: false,
          error: 'User not found',
          availableUsers: testUsers.map(u => u.name)
        };
      }

      // For demo purposes, we'll accept any password or no password
      // In production, you'd verify the actual password here
      
      // Generate JWT token
      const token = this.generateToken(user);
      
      // Get user's current fitness data
      const fitnessData = mockFitnessData.generateFitnessData(user.id);

      return {
        success: true,
        message: `Welcome ${user.name}!`,
        user: {
          id: user.id,
          name: user.name,
          profile: user.profile,
          fitnessLevel: user.fitnessLevel
        },
        token,
        currentFitnessData: fitnessData
      };

    } catch (error) {
      console.error('Authentication error:', error);
      return {
        success: false,
        error: 'Authentication failed'
      };
    }
  }

  // Authenticate user by ID (existing method)
  authenticateById(userId) {
    try {
      const user = mockFitnessData.getUserProfile(userId);
      
      if (!user) {
        return {
          success: false,
          error: 'User ID not found'
        };
      }

      const token = this.generateToken(user);
      const fitnessData = mockFitnessData.generateFitnessData(user.id);

      return {
        success: true,
        message: `Welcome ${user.name}!`,
        user: {
          id: user.id,
          name: user.name,
          profile: user.profile,
          fitnessLevel: user.fitnessLevel
        },
        token,
        currentFitnessData: fitnessData
      };

    } catch (error) {
      console.error('Authentication error:', error);
      return {
        success: false,
        error: 'Authentication failed'
      };
    }
  }

  // Generate JWT token
  generateToken(user) {
    const payload = {
      userId: user.id,
      name: user.name,
      profile: user.profile,
      iat: Math.floor(Date.now() / 1000)
    };

    return jwt.sign(payload, this.JWT_SECRET, { 
      expiresIn: this.JWT_EXPIRES_IN 
    });
  }

  // Verify JWT token
  verifyToken(token) {
    try {
      const decoded = jwt.verify(token, this.JWT_SECRET);
      return {
        success: true,
        user: decoded
      };
    } catch (error) {
      return {
        success: false,
        error: 'Invalid or expired token'
      };
    }
  }

  // Get user by name (helper method)
  getUserByName(name) {
    const testUsers = mockFitnessData.getTestUsers();
    return testUsers.find(u => 
      u.name.toLowerCase() === name.toLowerCase()
    );
  }

  // Get all available user names for login
  getAvailableUserNames() {
    const testUsers = mockFitnessData.getTestUsers();
    return testUsers.map(user => ({
      name: user.name,
      profile: user.profile,
      description: this.getProfileDescription(user.profile)
    }));
  }

  // Helper method for profile descriptions
  getProfileDescription(profile) {
    const descriptions = {
      'active': 'Regular exerciser with good fitness habits',
      'moderate': 'Moderately active lifestyle with occasional workouts',
      'sedentary': 'Low activity levels, minimal exercise',
      'athlete': 'High-performance athlete with intensive training',
      'recovering': 'Recovering from injury, building back fitness'
    };
    
    return descriptions[profile] || 'Standard fitness profile';
  }

  // Middleware to protect routes
  authenticateToken(req, res, next) {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1]; // Bearer TOKEN

    if (!token) {
      return res.status(401).json({
        success: false,
        error: 'Access token required'
      });
    }

    const verification = this.verifyToken(token);
    if (!verification.success) {
      return res.status(403).json({
        success: false,
        error: verification.error
      });
    }

    req.user = verification.user;
    next();
  }
}

module.exports = new AuthService();
