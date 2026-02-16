import { useEffect, useState } from 'react';
import { getBlockchainState, getHealthCheck } from '../services/blockchainService';

/**
 * Hook to fetch and monitor blockchain state
 */
export const useBlockchainState = () => {
  const [state, setState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchState = async () => {
      try {
        const data = await getBlockchainState();
        setState(data);
        setError(null);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchState();
    const interval = setInterval(fetchState, 5000);
    return () => clearInterval(interval);
  }, []);

  return { state, loading, error };
};

/**
 * Hook to check blockchain health
 */
export const useBlockchainHealth = () => {
  const [isHealthy, setIsHealthy] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const checkHealth = async () => {
      try {
        const health = await getHealthCheck();
        setIsHealthy(health.status === 'healthy');
      } catch (err) {
        setIsHealthy(false);
      } finally {
        setLoading(false);
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 10000);
    return () => clearInterval(interval);
  }, []);

  return { isHealthy, loading };
};
