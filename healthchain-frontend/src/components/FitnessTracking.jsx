import React, { useState, useEffect } from 'react';
import { useBlockchain } from '../contexts/BlockchainContext';
import {
  submitFitnessData,
  getFitnessData,
  getWellnessMetrics,
  getDiscount
} from '../services/blockchainService';

export default function FitnessTracking() {
  const { userAddress } = useBlockchain();
  const [fitnessData, setFitnessData] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [discount, setDiscount] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    userID: '',
    steps: '',
    heartRate: '',
    sleep: ''
  });

  // Fetch fitness data on mount
  useEffect(() => {
    if (formData.userID) {
      fetchFitnessData();
      fetchMetrics();
      fetchDiscount();
    }
  }, [formData.userID]);

  const fetchFitnessData = async () => {
    try {
      setLoading(true);
      const result = await getFitnessData(formData.userID);
      setFitnessData(result.fitness_data || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fetchMetrics = async () => {
    try {
      const result = await getWellnessMetrics(formData.userID);
      setMetrics(result);
    } catch (err) {
      console.error('Failed to fetch metrics:', err);
    }
  };

  const fetchDiscount = async () => {
    try {
      const result = await getDiscount(formData.userID);
      setDiscount(result);
    } catch (err) {
      console.error('Failed to fetch discount:', err);
    }
  };

  const handleSubmitFitness = async (e) => {
    e.preventDefault();

    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      await submitFitnessData(
        userAddress,
        formData.userID,
        formData.steps,
        formData.heartRate,
        formData.sleep
      );

      setMessage('Fitness data submitted successfully');
      setFormData({ ...formData, steps: '', heartRate: '', sleep: '' });

      // Refresh data
      await fetchFitnessData();
      await fetchMetrics();
      await fetchDiscount();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fitness-tracking">
      <h2>Fitness Tracking</h2>

      {/* Messages */}
      {error && <div className="error-message">{error}</div>}
      {message && <div className="success-message">{message}</div>}

      {/* User ID Input */}
      <div className="user-id-section">
        <input
          type="text"
          placeholder="Enter User ID"
          value={formData.userID}
          onChange={(e) =>
            setFormData({ ...formData, userID: e.target.value })
          }
          className="user-id-input"
        />
      </div>

      {/* Submit Fitness Form */}
      <form onSubmit={handleSubmitFitness} className="fitness-form">
        <h3>Submit Fitness Data</h3>

        <input
          type="number"
          placeholder="Steps"
          value={formData.steps}
          onChange={(e) =>
            setFormData({ ...formData, steps: e.target.value })
          }
          required
        />

        <input
          type="number"
          placeholder="Heart Rate (bpm)"
          value={formData.heartRate}
          onChange={(e) =>
            setFormData({ ...formData, heartRate: e.target.value })
          }
          required
        />

        <input
          type="number"
          step="0.5"
          placeholder="Sleep Hours"
          value={formData.sleep}
          onChange={(e) =>
            setFormData({ ...formData, sleep: e.target.value })
          }
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Submitting...' : 'Submit Fitness Data'}
        </button>
      </form>

      {/* Wellness Metrics */}
      {metrics && (
        <div className="metrics-card">
          <h3>Wellness Metrics (Last 30 Days)</h3>
          <div className="metrics-grid">
            <div className="metric">
              <label>Average Steps</label>
              <value>{Math.round(metrics.average_steps)}</value>
            </div>
            <div className="metric">
              <label>Average Heart Rate</label>
              <value>{Math.round(metrics.average_heart_rate)} bpm</value>
            </div>
            <div className="metric">
              <label>Average Sleep</label>
              <value>{metrics.average_sleep.toFixed(1)} hours</value>
            </div>
            <div className="metric">
              <label>Wellness Score</label>
              <value>{Math.round(metrics.wellness_score)}/100</value>
            </div>
          </div>
        </div>
      )}

      {/* Premium Discount */}
      {discount && (
        <div className="discount-card">
          <h3>Premium Discount</h3>
          <div className="discount-info">
            <p>
              <strong>Discount:</strong>{' '}
              <span className="discount-value">
                {discount.discount_percentage}%
              </span>
            </p>
            <p>
              <strong>Calculation Date:</strong>{' '}
              {new Date(discount.calculation_date).toLocaleDateString()}
            </p>
            {discount.details && (
              <div className="discount-details">
                <p>
                  <strong>Details:</strong>
                </p>
                <ul>
                  {Object.entries(discount.details).map(([key, value]) => (
                    <li key={key}>
                      {key}: {value}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Fitness Data History */}
      <div className="fitness-history">
        <h3>Fitness Data History ({fitnessData.length})</h3>

        {loading && <p>Loading...</p>}

        {fitnessData.length === 0 && !loading && (
          <p>No fitness data found</p>
        )}

        {fitnessData.map((data) => (
          <div key={data.id} className="fitness-entry">
            <div className="entry-date">
              {new Date(data.timestamp).toLocaleDateString()}
            </div>
            <div className="entry-data">
              <span>Steps: {data.steps}</span>
              <span>Heart Rate: {data.heart_rate} bpm</span>
              <span>Sleep: {data.sleep_hours} hours</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
