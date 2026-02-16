import React, { useState, useEffect } from 'react';
import { useBlockchain } from '../contexts/BlockchainContext';
import {
  createPolicy,
  getAllPolicies,
  activatePolicy,
  deactivatePolicy
} from '../services/blockchainService';

export default function PolicyManagement() {
  const { userAddress, setAddress } = useBlockchain();
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    holderID: '',
    coverage: '',
    premium: ''
  });

  // Fetch policies on mount and auto-populate holder ID
  useEffect(() => {
    fetchPolicies();
    // Auto-populate holder ID with user address if available
    if (userAddress && !formData.holderID) {
      setFormData(prev => ({ ...prev, holderID: userAddress }));
    }
  }, [userAddress]);

  const fetchPolicies = async () => {
    try {
      setLoading(true);
      const result = await getAllPolicies();
      setPolicies(result.policies || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreatePolicy = async (e) => {
    e.preventDefault();

    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const result = await createPolicy(
        userAddress,
        formData.holderID,
        formData.coverage,
        formData.premium
      );

      setMessage(`Policy created successfully: ${result.policy_id}`);
      setFormData({ holderID: '', coverage: '', premium: '' });

      // Refresh policies
      await fetchPolicies();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleActivatePolicy = async (policyId) => {
    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      await activatePolicy(userAddress, policyId);
      setMessage(`Policy ${policyId} activated`);
      await fetchPolicies();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeactivatePolicy = async (policyId) => {
    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      await deactivatePolicy(userAddress, policyId);
      setMessage(`Policy ${policyId} deactivated`);
      await fetchPolicies();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="policy-management">
      <h2>Policy Management</h2>

      {/* Address Input */}
      <div className="address-section">
        <input
          type="text"
          placeholder="Enter your address"
          value={userAddress || ''}
          onChange={(e) => setAddress(e.target.value)}
          className="address-input"
        />
      </div>

      {/* Messages */}
      {error && <div className="error-message">{error}</div>}
      {message && <div className="success-message">{message}</div>}

      {/* Create Policy Form */}
      <form onSubmit={handleCreatePolicy} className="policy-form">
        <h3>Create New Policy</h3>

        <div className="form-group">
          <label>Holder ID (Auto-filled with your address)</label>
          <input
            type="text"
            placeholder="Holder ID"
            value={formData.holderID}
            onChange={(e) =>
              setFormData({ ...formData, holderID: e.target.value })
            }
            title="This should be your wallet address"
            required
          />
          {userAddress && (
            <small style={{ color: '#666', marginTop: '5px', display: 'block' }}>
              Current address: {userAddress}
            </small>
          )}
        </div>

        <div className="form-group">
          <label>Coverage Amount</label>
          <input
            type="number"
            placeholder="Coverage Amount"
            value={formData.coverage}
            onChange={(e) =>
              setFormData({ ...formData, coverage: e.target.value })
            }
            required
          />
        </div>

        <div className="form-group">
          <label>Premium</label>
          <input
            type="number"
            placeholder="Premium"
            value={formData.premium}
            onChange={(e) =>
              setFormData({ ...formData, premium: e.target.value })
            }
            required
          />
        </div>

        <button type="submit" disabled={loading}>
          {loading ? 'Creating...' : 'Create Policy'}
        </button>
      </form>

      {/* Policies List */}
      <div className="policies-list">
        <h3>Policies ({policies.length})</h3>

        {loading && <p>Loading...</p>}

        {policies.length === 0 && !loading && <p>No policies found</p>}

        {policies.map((policy) => (
          <div key={policy.id} className="policy-card">
            <div className="policy-header">
              <h4>{policy.id}</h4>
              <span className={`status ${policy.status.toLowerCase()}`}>
                {policy.status}
              </span>
            </div>

            <div className="policy-details">
              <p>
                <strong>Holder:</strong> {policy.holder_id}
              </p>
              <p>
                <strong>Coverage:</strong> ₹{policy.coverage_amount}
              </p>
              <p>
                <strong>Premium:</strong> ₹{policy.premium}
              </p>
              <p>
                <strong>Discount:</strong> {policy.discount_percentage}%
              </p>
              <p>
                <strong>Created:</strong>{' '}
                {new Date(policy.created_at).toLocaleDateString()}
              </p>
            </div>

            <div className="policy-actions">
              {policy.status === 'ACTIVE' ? (
                <button
                  onClick={() => handleDeactivatePolicy(policy.id)}
                  className="btn-deactivate"
                >
                  Deactivate
                </button>
              ) : (
                <button
                  onClick={() => handleActivatePolicy(policy.id)}
                  className="btn-activate"
                >
                  Activate
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
