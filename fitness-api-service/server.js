const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3001;

// Security middleware
app.use(helmet());
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:5173',
  credentials: true
}));

// Rate limiting
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100 // limit each IP to 100 requests per windowMs
});
app.use(limiter);

app.use(express.json());

// Import routes
const authRoutes = require('./routes/auth');
const googleFitRoutes = require('./routes/googleFit');
const blockchainRoutes = require('./routes/blockchain');
const fraudDetectionRoutes = require('./routes/fraudDetection');
const testUsersRoutes = require('./routes/testUsers');
const wellnessRewardsRoutes = require('./routes/wellnessRewards');

// API routes
app.use('/api/auth', authRoutes);
app.use('/api/google-fit', googleFitRoutes);
app.use('/api/blockchain', blockchainRoutes);
app.use('/api/fraud-detection', fraudDetectionRoutes);
app.use('/api/test-users', testUsersRoutes);
app.use('/api/wellness', wellnessRewardsRoutes);

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    service: 'HealthChain Fitness API',
    version: '1.0.0'
  });
});

// Error handling middleware
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    error: 'Internal Server Error',
    message: process.env.NODE_ENV === 'development' ? err.message : 'Something went wrong'
  });
});

// 404 handler
app.use('*', (req, res) => {
  res.status(404).json({
    error: 'Not Found',
    message: 'The requested endpoint does not exist'
  });
});

app.listen(PORT, () => {
  console.log(`🚀 HealthChain Fitness API Server running on port ${PORT}`);
  console.log(`📊 Health check: http://localhost:${PORT}/health`);
  console.log(`🔗 Blockchain integration: Active`);
  console.log(`🏃‍♂️ Google Fit Mock API: 2 test user profiles (No external dependencies)`);
  console.log(`🔐 Authentication: http://localhost:${PORT}/api/auth`);
  console.log(`👥 Available users: John Doe, Jane Smith`);
  console.log(`📱 Google Fit endpoints: http://localhost:${PORT}/api/google-fit`);
  console.log(`📄 Document Verification: http://localhost:${PORT}/api/documents`);
});
