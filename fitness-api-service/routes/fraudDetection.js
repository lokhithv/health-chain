const express = require('express');
const router = express.Router();

class FraudDetectionService {
  constructor() {
    this.suspiciousPatterns = new Map();
    this.userBaselines = new Map();
  }

  // Analyze fitness data for fraud patterns
  analyzeData(userId, fitnessData, historicalData = []) {
    const anomalies = [];
    const riskScore = this.calculateRiskScore(fitnessData, historicalData);
    
    // Check for unrealistic values
    if (fitnessData.dailySteps > 50000) {
      anomalies.push({
        type: 'UNREALISTIC_STEPS',
        severity: 'HIGH',
        message: `Daily steps (${fitnessData.dailySteps}) exceed realistic maximum`,
        riskIncrease: 40
      });
    }

    if (fitnessData.weeklyWorkouts > 21) {
      anomalies.push({
        type: 'EXCESSIVE_WORKOUTS',
        severity: 'HIGH',
        message: `Weekly workouts (${fitnessData.weeklyWorkouts}) exceed realistic maximum`,
        riskIncrease: 35
      });
    }

    if (fitnessData.heartRate > 200 || fitnessData.heartRate < 40) {
      anomalies.push({
        type: 'ABNORMAL_HEART_RATE',
        severity: 'MEDIUM',
        message: `Heart rate (${fitnessData.heartRate}) outside normal range`,
        riskIncrease: 25
      });
    }

    // Check for sudden improvements
    if (historicalData.length > 0) {
      const recentAverage = this.calculateRecentAverage(historicalData);
      const improvement = this.calculateImprovement(fitnessData, recentAverage);
      
      if (improvement.steps > 300) { // 300% improvement
        anomalies.push({
          type: 'SUDDEN_IMPROVEMENT',
          severity: 'HIGH',
          message: `Sudden ${improvement.steps}% increase in daily steps`,
          riskIncrease: 50
        });
      }
    }

    // Check for data consistency
    const consistencyScore = this.checkDataConsistency(fitnessData);
    if (consistencyScore < 0.3) {
      anomalies.push({
        type: 'INCONSISTENT_DATA',
        severity: 'MEDIUM',
        message: 'Fitness metrics show inconsistent patterns',
        riskIncrease: 30
      });
    }

    // Check for device switching patterns
    const deviceSwitchingRisk = this.analyzeDeviceSwitching(userId, fitnessData);
    if (deviceSwitchingRisk > 0.7) {
      anomalies.push({
        type: 'SUSPICIOUS_DEVICE_SWITCHING',
        severity: 'HIGH',
        message: 'Frequent device switching detected',
        riskIncrease: 45
      });
    }

    return {
      userId,
      timestamp: new Date().toISOString(),
      riskScore: Math.min(100, riskScore + anomalies.reduce((sum, a) => sum + a.riskIncrease, 0)),
      anomalies,
      recommendation: this.getRecommendation(riskScore, anomalies),
      requiresManualReview: riskScore > 60 || anomalies.some(a => a.severity === 'HIGH')
    };
  }

  calculateRiskScore(fitnessData, historicalData) {
    let baseRisk = 0;
    
    // Base risk factors
    if (!historicalData || historicalData.length < 7) baseRisk += 20; // New user
    if (fitnessData.source === 'manual_entry') baseRisk += 30; // Manual data entry
    
    return baseRisk;
  }

  calculateRecentAverage(historicalData) {
    const recent = historicalData.slice(-7); // Last 7 days
    return {
      dailySteps: recent.reduce((sum, d) => sum + d.dailySteps, 0) / recent.length,
      weeklyWorkouts: recent.reduce((sum, d) => sum + d.weeklyWorkouts, 0) / recent.length,
      heartRate: recent.reduce((sum, d) => sum + d.heartRate, 0) / recent.length
    };
  }

  calculateImprovement(current, baseline) {
    return {
      steps: baseline.dailySteps > 0 ? ((current.dailySteps - baseline.dailySteps) / baseline.dailySteps) * 100 : 0,
      workouts: baseline.weeklyWorkouts > 0 ? ((current.weeklyWorkouts - baseline.weeklyWorkouts) / baseline.weeklyWorkouts) * 100 : 0,
      heartRate: baseline.heartRate > 0 ? Math.abs((current.heartRate - baseline.heartRate) / baseline.heartRate) * 100 : 0
    };
  }

  checkDataConsistency(fitnessData) {
    // Check if fitness metrics correlate logically
    let consistencyScore = 1.0;
    
    // High steps should correlate with workouts
    if (fitnessData.dailySteps > 15000 && fitnessData.weeklyWorkouts === 0) {
      consistencyScore -= 0.3;
    }
    
    // Very high workouts should correlate with elevated heart rate
    if (fitnessData.weeklyWorkouts > 10 && fitnessData.heartRate < 60) {
      consistencyScore -= 0.4;
    }
    
    // Sleep and activity correlation
    if (fitnessData.sleepHours < 4 && fitnessData.dailySteps > 20000) {
      consistencyScore -= 0.3;
    }
    
    return Math.max(0, consistencyScore);
  }

  analyzeDeviceSwitching(userId, fitnessData) {
    // Track device switching patterns (simplified)
    const userPattern = this.suspiciousPatterns.get(userId) || { deviceSwitches: 0, lastDevice: null };
    
    if (userPattern.lastDevice && userPattern.lastDevice !== fitnessData.source) {
      userPattern.deviceSwitches++;
    }
    
    userPattern.lastDevice = fitnessData.source;
    this.suspiciousPatterns.set(userId, userPattern);
    
    // Return risk score based on switching frequency
    return Math.min(1.0, userPattern.deviceSwitches / 10);
  }

  getRecommendation(riskScore, anomalies) {
    if (riskScore > 80) {
      return {
        action: 'REJECT_AUTOMATIC_PROCESSING',
        message: 'High fraud risk detected. Require manual verification.',
        suggestedActions: ['Request additional documentation', 'Verify device ownership', 'Contact user for clarification']
      };
    } else if (riskScore > 60) {
      return {
        action: 'REQUIRE_ADDITIONAL_VERIFICATION',
        message: 'Moderate fraud risk. Additional verification recommended.',
        suggestedActions: ['Cross-verify with multiple data sources', 'Check recent activity patterns']
      };
    } else if (riskScore > 30) {
      return {
        action: 'MONITOR_CLOSELY',
        message: 'Low-moderate risk. Monitor for patterns.',
        suggestedActions: ['Track future submissions', 'Flag for pattern analysis']
      };
    } else {
      return {
        action: 'APPROVE_AUTOMATIC_PROCESSING',
        message: 'Low fraud risk. Safe for automatic processing.',
        suggestedActions: ['Process normally', 'Update user baseline']
      };
    }
  }

  // Machine Learning-based pattern detection (simplified)
  detectAnomalousPatterns(userId, fitnessDataHistory) {
    if (fitnessDataHistory.length < 14) return { anomalyScore: 0, patterns: [] };
    
    const patterns = [];
    
    // Detect weekly patterns
    const weeklyPattern = this.analyzeWeeklyPatterns(fitnessDataHistory);
    if (weeklyPattern.anomalyScore > 0.7) {
      patterns.push({
        type: 'WEEKLY_ANOMALY',
        description: 'Unusual weekly activity patterns detected',
        confidence: weeklyPattern.anomalyScore
      });
    }
    
    // Detect correlation anomalies
    const correlationAnomaly = this.analyzeMetricCorrelations(fitnessDataHistory);
    if (correlationAnomaly.anomalyScore > 0.6) {
      patterns.push({
        type: 'CORRELATION_ANOMALY',
        description: 'Fitness metrics show unusual correlations',
        confidence: correlationAnomaly.anomalyScore
      });
    }
    
    return {
      anomalyScore: Math.max(...patterns.map(p => p.confidence), 0),
      patterns
    };
  }

  analyzeWeeklyPatterns(data) {
    // Simplified weekly pattern analysis
    const weekdays = data.filter((_, i) => i % 7 < 5); // Mon-Fri
    const weekends = data.filter((_, i) => i % 7 >= 5); // Sat-Sun
    
    const weekdayAvg = weekdays.reduce((sum, d) => sum + d.dailySteps, 0) / weekdays.length;
    const weekendAvg = weekends.reduce((sum, d) => sum + d.dailySteps, 0) / weekends.length;
    
    // Unusual if weekend activity is significantly higher than weekday
    const ratio = weekendAvg / (weekdayAvg || 1);
    const anomalyScore = ratio > 2.0 ? Math.min(1.0, ratio / 3.0) : 0;
    
    return { anomalyScore, weekdayAvg, weekendAvg, ratio };
  }

  analyzeMetricCorrelations(data) {
    // Calculate correlation between steps and heart rate
    const stepsData = data.map(d => d.dailySteps);
    const heartRateData = data.map(d => d.heartRate);
    
    const correlation = this.calculateCorrelation(stepsData, heartRateData);
    
    // Negative correlation between steps and heart rate is suspicious
    const anomalyScore = correlation < -0.3 ? Math.abs(correlation) : 0;
    
    return { anomalyScore, correlation };
  }

  calculateCorrelation(x, y) {
    const n = x.length;
    const sumX = x.reduce((a, b) => a + b, 0);
    const sumY = y.reduce((a, b) => a + b, 0);
    const sumXY = x.reduce((sum, xi, i) => sum + xi * y[i], 0);
    const sumX2 = x.reduce((sum, xi) => sum + xi * xi, 0);
    const sumY2 = y.reduce((sum, yi) => sum + yi * yi, 0);
    
    const numerator = n * sumXY - sumX * sumY;
    const denominator = Math.sqrt((n * sumX2 - sumX * sumX) * (n * sumY2 - sumY * sumY));
    
    return denominator === 0 ? 0 : numerator / denominator;
  }
}

const fraudDetectionService = new FraudDetectionService();

// Analyze fitness data for fraud
router.post('/analyze', async (req, res) => {
  try {
    const { userId, fitnessData, historicalData } = req.body;
    
    if (!userId || !fitnessData) {
      return res.status(400).json({
        success: false,
        error: 'Missing required fields: userId and fitnessData'
      });
    }

    const analysis = fraudDetectionService.analyzeData(userId, fitnessData, historicalData);
    
    res.json({
      success: true,
      analysis
    });

  } catch (error) {
    console.error('Fraud detection error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to analyze data for fraud'
    });
  }
});

// Get user risk profile
router.get('/risk-profile/:userId', async (req, res) => {
  try {
    const { userId } = req.params;
    
    // In production, fetch from database
    const mockHistoricalData = generateMockHistoricalData(userId);
    const patterns = fraudDetectionService.detectAnomalousPatterns(userId, mockHistoricalData);
    
    res.json({
      success: true,
      userId,
      riskProfile: {
        overallRiskScore: patterns.anomalyScore * 100,
        detectedPatterns: patterns.patterns,
        recommendations: fraudDetectionService.getRecommendation(patterns.anomalyScore * 100, []),
        lastAnalyzed: new Date().toISOString()
      }
    });

  } catch (error) {
    console.error('Risk profile error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to generate risk profile'
    });
  }
});

// Batch analysis for multiple users
router.post('/batch-analyze', async (req, res) => {
  try {
    const { analyses } = req.body;
    
    const results = analyses.map(({ userId, fitnessData, historicalData }) => {
      return {
        userId,
        analysis: fraudDetectionService.analyzeData(userId, fitnessData, historicalData)
      };
    });
    
    res.json({
      success: true,
      results,
      summary: {
        total: results.length,
        highRisk: results.filter(r => r.analysis.riskScore > 60).length,
        requiresReview: results.filter(r => r.analysis.requiresManualReview).length
      }
    });

  } catch (error) {
    console.error('Batch analysis error:', error);
    res.status(500).json({
      success: false,
      error: 'Failed to perform batch analysis'
    });
  }
});

// Helper function to generate mock historical data
function generateMockHistoricalData(userId) {
  const data = [];
  const baseSteps = 8000 + Math.random() * 4000;
  
  for (let i = 0; i < 30; i++) {
    data.push({
      date: new Date(Date.now() - i * 24 * 60 * 60 * 1000).toISOString(),
      dailySteps: Math.floor(baseSteps + (Math.random() - 0.5) * 2000),
      weeklyWorkouts: Math.floor(2 + Math.random() * 4),
      sleepHours: Math.floor(6 + Math.random() * 3),
      heartRate: Math.floor(60 + Math.random() * 40),
      source: 'google_fit'
    });
  }
  
  return data;
}

module.exports = router;
