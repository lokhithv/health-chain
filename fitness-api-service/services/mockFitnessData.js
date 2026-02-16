// Mock Fitness Data Service
// Provides dummy fitness data for testing without external API dependencies

class MockFitnessDataService {
  constructor() {
    // Test user accounts with different fitness profiles (Google Fit only)
    this.testUsers = {
      'google-fit-user-1': {
        id: 'google-fit-user-1',
        name: 'John Doe',
        profile: 'active',
        baseSteps: 8500,
        baseHeartRate: 70,
        baseSleepHours: 7.5,
        fitnessLevel: 'high'
      },
      'google-fit-user-2': {
        id: 'google-fit-user-2',
        name: 'Jane Smith',
        profile: 'moderate',
        baseSteps: 6200,
        baseHeartRate: 75,
        baseSleepHours: 8.0,
        fitnessLevel: 'medium'
      }
    };
  }

  // Get all available test users
  getTestUsers() {
    return Object.values(this.testUsers);
  }

  // Get user profile
  getUserProfile(userId) {
    return this.testUsers[userId] || null;
  }

  // Generate realistic fitness data for a user
  generateFitnessData(userId, date = null) {
    const user = this.testUsers[userId];
    if (!user) {
      throw new Error(`Test user ${userId} not found`);
    }

    const targetDate = date ? new Date(date) : new Date();
    const dayOfWeek = targetDate.getDay(); // 0 = Sunday, 6 = Saturday
    const isWeekend = dayOfWeek === 0 || dayOfWeek === 6;
    
    // Add some realistic variation based on day of week and user profile
    const weekendMultiplier = isWeekend ? 1.2 : 1.0;
    const randomVariation = 0.8 + (Math.random() * 0.4); // 80% to 120%
    
    // Generate steps with realistic patterns
    const dailySteps = Math.round(
      user.baseSteps * weekendMultiplier * randomVariation
    );

    // Generate heart rate with some variation
    const heartRate = Math.round(
      user.baseHeartRate + (Math.random() * 10 - 5) // ±5 bpm variation
    );

    // Generate sleep hours with variation
    const sleepHours = Math.round(
      (user.baseSleepHours + (Math.random() * 2 - 1)) * 10
    ) / 10; // ±1 hour variation, rounded to 1 decimal

    // Calculate calories based on steps and user profile
    const baseCalories = this.calculateCalories(dailySteps, user.fitnessLevel);
    
    // Calculate distance (rough estimate: 2000 steps = 1 mile)
    const distance = Math.round((dailySteps / 2000) * 10) / 10;

    // Generate workout data
    const weeklyWorkouts = this.generateWeeklyWorkouts(user.profile);

    return {
      userId,
      date: targetDate.toISOString().split('T')[0],
      timestamp: new Date().toISOString(),
      dailySteps,
      heartRate,
      sleepHours,
      calories: baseCalories,
      distance,
      weeklyWorkouts,
      source: 'mock_fitness_data',
      userProfile: user.profile,
      fitnessLevel: user.fitnessLevel
    };
  }

  // Generate weekly fitness summary
  generateWeeklyData(userId) {
    const user = this.testUsers[userId];
    if (!user) {
      throw new Error(`Test user ${userId} not found`);
    }

    const endDate = new Date();
    const weeklyData = [];
    let totalSteps = 0;

    // Generate data for the past 7 days
    for (let i = 6; i >= 0; i--) {
      const date = new Date(endDate.getTime() - i * 24 * 60 * 60 * 1000);
      const dayData = this.generateFitnessData(userId, date);
      weeklyData.push(dayData);
      totalSteps += dayData.dailySteps;
    }

    const averageDailySteps = Math.round(totalSteps / 7);
    const activeDays = weeklyData.filter(day => day.dailySteps > 1000).length;

    return {
      userId,
      period: `${weeklyData[0].date} to ${weeklyData[6].date}`,
      totalSteps,
      averageDailySteps,
      activeDays,
      dailyBreakdown: weeklyData,
      weeklyWorkouts: this.generateWeeklyWorkouts(user.profile),
      source: 'mock_fitness_data'
    };
  }

  // Generate monthly trends
  generateMonthlyTrends(userId) {
    const user = this.testUsers[userId];
    if (!user) {
      throw new Error(`Test user ${userId} not found`);
    }

    const trends = {
      userId,
      month: new Date().toISOString().slice(0, 7), // YYYY-MM format
      averageSteps: user.baseSteps,
      averageHeartRate: user.baseHeartRate,
      averageSleepHours: user.baseSleepHours,
      totalWorkouts: this.generateWeeklyWorkouts(user.profile) * 4,
      fitnessScore: this.calculateFitnessScore(user),
      trends: {
        steps: this.generateTrend(user.profile),
        heartRate: 'stable',
        sleep: this.generateSleepTrend(user.profile),
        workouts: this.generateWorkoutTrend(user.profile)
      },
      source: 'mock_fitness_data'
    };

    return trends;
  }

  // Calculate calories based on steps and fitness level
  calculateCalories(steps, fitnessLevel) {
    const baseCaloriesPerStep = {
      'low': 0.04,
      'medium': 0.045,
      'high': 0.05,
      'very_high': 0.055
    };

    const caloriesPerStep = baseCaloriesPerStep[fitnessLevel] || 0.045;
    return Math.round(steps * caloriesPerStep + 1800); // Base metabolic rate + activity
  }

  // Generate weekly workout count based on profile
  generateWeeklyWorkouts(profile) {
    const workoutRanges = {
      'sedentary': [0, 2],
      'moderate': [2, 4],
      'active': [4, 6],
      'athlete': [6, 10],
      'recovering': [1, 3]
    };

    const range = workoutRanges[profile] || [2, 4];
    return Math.floor(Math.random() * (range[1] - range[0] + 1)) + range[0];
  }

  // Calculate overall fitness score
  calculateFitnessScore(user) {
    const scores = {
      'sedentary': 45,
      'moderate': 65,
      'active': 80,
      'athlete': 95,
      'recovering': 55
    };

    const baseScore = scores[user.profile] || 65;
    const variation = Math.random() * 10 - 5; // ±5 points variation
    return Math.max(0, Math.min(100, Math.round(baseScore + variation)));
  }

  // Generate trend indicators
  generateTrend(profile) {
    const trends = ['improving', 'stable', 'declining'];
    const probabilities = {
      'sedentary': [0.3, 0.4, 0.3],
      'moderate': [0.4, 0.5, 0.1],
      'active': [0.5, 0.4, 0.1],
      'athlete': [0.3, 0.6, 0.1],
      'recovering': [0.6, 0.3, 0.1]
    };

    const probs = probabilities[profile] || [0.33, 0.34, 0.33];
    const random = Math.random();
    
    if (random < probs[0]) return trends[0];
    if (random < probs[0] + probs[1]) return trends[1];
    return trends[2];
  }

  // Generate sleep trend
  generateSleepTrend(profile) {
    const sleepTrends = {
      'sedentary': 'irregular',
      'moderate': 'stable',
      'active': 'good',
      'athlete': 'excellent',
      'recovering': 'improving'
    };

    return sleepTrends[profile] || 'stable';
  }

  // Generate workout trend
  generateWorkoutTrend(profile) {
    const workoutTrends = {
      'sedentary': 'low',
      'moderate': 'consistent',
      'active': 'increasing',
      'athlete': 'intense',
      'recovering': 'gradual'
    };

    return workoutTrends[profile] || 'consistent';
  }

  // Simulate authentication (always succeeds for test users)
  authenticateUser(userId) {
    if (this.testUsers[userId]) {
      return {
        success: true,
        message: 'Mock authentication successful',
        userId,
        accessToken: `mock_token_${userId}_${Date.now()}`,
        expiresIn: 3600
      };
    }

    return {
      success: false,
      error: 'Test user not found'
    };
  }

  // Generate health insights based on user data
  generateHealthInsights(userId) {
    const user = this.testUsers[userId];
    if (!user) {
      throw new Error(`Test user ${userId} not found`);
    }

    const fitnessData = this.generateFitnessData(userId);
    const insights = [];

    // Step-based insights
    if (fitnessData.dailySteps < 5000) {
      insights.push({
        type: 'warning',
        category: 'activity',
        message: 'Consider increasing daily activity to reach 10,000 steps',
        recommendation: 'Take short walks throughout the day'
      });
    } else if (fitnessData.dailySteps > 10000) {
      insights.push({
        type: 'positive',
        category: 'activity',
        message: 'Great job! You\'re exceeding daily step goals',
        recommendation: 'Keep up the excellent work'
      });
    }

    // Heart rate insights
    if (fitnessData.heartRate > 100) {
      insights.push({
        type: 'warning',
        category: 'heart_rate',
        message: 'Elevated resting heart rate detected',
        recommendation: 'Consider consulting with a healthcare provider'
      });
    } else if (fitnessData.heartRate < 60 && user.profile !== 'athlete') {
      insights.push({
        type: 'info',
        category: 'heart_rate',
        message: 'Low resting heart rate - could indicate good fitness',
        recommendation: 'Monitor for any symptoms'
      });
    }

    // Sleep insights
    if (fitnessData.sleepHours < 6) {
      insights.push({
        type: 'warning',
        category: 'sleep',
        message: 'Insufficient sleep detected',
        recommendation: 'Aim for 7-9 hours of sleep per night'
      });
    } else if (fitnessData.sleepHours > 9) {
      insights.push({
        type: 'info',
        category: 'sleep',
        message: 'High sleep duration',
        recommendation: 'Ensure sleep quality is good'
      });
    }

    return {
      userId,
      date: new Date().toISOString().split('T')[0],
      insights,
      overallScore: this.calculateFitnessScore(user),
      source: 'mock_fitness_data'
    };
  }
}

module.exports = new MockFitnessDataService();
