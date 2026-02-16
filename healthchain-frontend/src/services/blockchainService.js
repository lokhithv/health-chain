/**
 * Blockchain Service - Private Blockchain Integration
 * Replaces Web3.js contract calls with REST API calls
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// ============================================================================
// POLICY ENDPOINTS
// ============================================================================

export const createPolicy = async (sender, holderID, coverage, premium) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        sender,
        holder_id: holderID,
        coverage_amount: parseFloat(coverage),
        premium: parseFloat(premium)
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to create policy');
    }

    return await response.json();
  } catch (error) {
    console.error('Error creating policy:', error);
    throw error;
  }
};

export const getPolicy = async (policyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies/${policyId}`);

    if (!response.ok) {
      throw new Error('Policy not found');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching policy:', error);
    throw error;
  }
};

export const getAllPolicies = async (skip = 0, limit = 100) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/policies?skip=${skip}&limit=${limit}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch policies');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching policies:', error);
    throw error;
  }
};

export const getPoliciesByHolder = async (holderId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies/holder/${holderId}`);

    if (!response.ok) {
      throw new Error('Failed to fetch policies');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching policies by holder:', error);
    throw error;
  }
};

export const activatePolicy = async (sender, policyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies/${policyId}/activate`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to activate policy');
    }

    return await response.json();
  } catch (error) {
    console.error('Error activating policy:', error);
    throw error;
  }
};

export const deactivatePolicy = async (sender, policyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies/${policyId}/deactivate`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to deactivate policy');
    }

    return await response.json();
  } catch (error) {
    console.error('Error deactivating policy:', error);
    throw error;
  }
};

export const deletePolicy = async (policyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/policies/${policyId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' }
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete policy');
    }

    return await response.json();
  } catch (error) {
    console.error('Error deleting policy:', error);
    throw error;
  }
};

// ============================================================================
// CLAIM ENDPOINTS
// ============================================================================

export const submitClaim = async (sender, policyId, amount, description) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        sender,
        policy_id: policyId,
        amount: parseFloat(amount),
        description
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to submit claim');
    }

    return await response.json();
  } catch (error) {
    console.error('Error submitting claim:', error);
    throw error;
  }
};

export const getClaim = async (claimId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/${claimId}`);

    if (!response.ok) {
      throw new Error('Claim not found');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching claim:', error);
    throw error;
  }
};

export const getAllClaims = async (skip = 0, limit = 100) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/claims?skip=${skip}&limit=${limit}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch claims');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching claims:', error);
    throw error;
  }
};

export const getClaimsByPolicy = async (policyId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/policy/${policyId}`);

    if (!response.ok) {
      throw new Error('Failed to fetch claims');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching claims by policy:', error);
    throw error;
  }
};

export const approveClaim = async (sender, claimId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/${claimId}/approve`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to approve claim');
    }

    return await response.json();
  } catch (error) {
    console.error('Error approving claim:', error);
    throw error;
  }
};

export const rejectClaim = async (sender, claimId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/${claimId}/reject`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to reject claim');
    }

    return await response.json();
  } catch (error) {
    console.error('Error rejecting claim:', error);
    throw error;
  }
};

export const payClaim = async (sender, claimId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/${claimId}/pay`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ sender })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to pay claim');
    }

    return await response.json();
  } catch (error) {
    console.error('Error paying claim:', error);
    throw error;
  }
};

export const deleteClaim = async (claimId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/claims/${claimId}`, {
      method: 'DELETE',
      headers: { 'Content-Type': 'application/json' }
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to delete claim');
    }

    return await response.json();
  } catch (error) {
    console.error('Error deleting claim:', error);
    throw error;
  }
};

// ============================================================================
// FITNESS ENDPOINTS
// ============================================================================

export const submitFitnessData = async (sender, userId, steps, heartRate, sleep, userSignature = null) => {
  try {
    const body = {
      sender,
      user_id: userId,
      steps: parseInt(steps),
      heart_rate: parseInt(heartRate),
      sleep_hours: parseFloat(sleep)
    };

    // Add user signature if provided
    if (userSignature) {
      body.user_signature = userSignature;
    }

    const response = await fetch(`${API_BASE_URL}/api/v1/fitness`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to submit fitness data');
    }

    return await response.json();
  } catch (error) {
    console.error('Error submitting fitness data:', error);
    throw error;
  }
};

export const getFitnessData = async (userId, skip = 0, limit = 100) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/fitness/${userId}?skip=${skip}&limit=${limit}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch fitness data');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching fitness data:', error);
    throw error;
  }
};

export const getRecentFitnessData = async (userId, days = 30) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/fitness/${userId}/recent?days=${days}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch recent fitness data');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching recent fitness data:', error);
    throw error;
  }
};

export const getWellnessMetrics = async (userId, days = 30) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/fitness/${userId}/metrics?days=${days}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch wellness metrics');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching wellness metrics:', error);
    throw error;
  }
};

export const getDiscount = async (userId, days = 30) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/fitness/${userId}/discount?days=${days}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch discount');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching discount:', error);
    throw error;
  }
};

export const redeemDiscount = async (userId, userSignature = null) => {
  try {
    const body = {};

    // Add user signature if provided
    if (userSignature) {
      body.user_signature = userSignature;
    }

    const response = await fetch(
      `${API_BASE_URL}/api/v1/fitness/${userId}/redeem-discount`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      }
    );

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Failed to redeem discount');
    }

    return await response.json();
  } catch (error) {
    console.error('Error redeeming discount:', error);
    throw error;
  }
};

// ============================================================================
// BLOCKCHAIN ENDPOINTS
// ============================================================================

export const getBlockchainState = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/blockchain/state`);

    if (!response.ok) {
      throw new Error('Failed to fetch blockchain state');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching blockchain state:', error);
    throw error;
  }
};

export const getAllBlocks = async (skip = 0, limit = 100) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/blockchain/blocks?skip=${skip}&limit=${limit}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch blocks');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching blocks:', error);
    throw error;
  }
};

export const getBlock = async (blockIndex) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/blockchain/blocks/${blockIndex}`);

    if (!response.ok) {
      throw new Error('Block not found');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching block:', error);
    throw error;
  }
};

export const getHealthCheck = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/health`);

    if (!response.ok) {
      throw new Error('Health check failed');
    }

    return await response.json();
  } catch (error) {
    console.error('Error health check:', error);
    throw error;
  }
};

// ============================================================================
// TRANSACTION ENDPOINTS
// ============================================================================

export const getTransaction = async (txId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/transactions/${txId}`);

    if (!response.ok) {
      throw new Error('Transaction not found');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching transaction:', error);
    throw error;
  }
};

export const getAllTransactions = async (skip = 0, limit = 100) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/transactions?skip=${skip}&limit=${limit}`
    );

    if (!response.ok) {
      throw new Error('Failed to fetch transactions');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching transactions:', error);
    throw error;
  }
};

export const getPendingTransactions = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/transactions/pending/all`);

    if (!response.ok) {
      throw new Error('Failed to fetch pending transactions');
    }

    return await response.json();
  } catch (error) {
    console.error('Error fetching pending transactions:', error);
    throw error;
  }
};
