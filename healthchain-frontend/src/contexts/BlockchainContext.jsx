import React, { createContext, useContext, useEffect, useState } from 'react';
import { getBlockchainState, getHealthCheck } from '../services/blockchainService';

const BlockchainContext = createContext();

export const BlockchainProvider = ({ children }) => {
  const [userAddress, setUserAddress] = useState(null);
  const [blockchainState, setBlockchainState] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch blockchain state
  const fetchBlockchainState = async () => {
    try {
      const state = await getBlockchainState();
      setBlockchainState(state);
      setError(null);
    } catch (err) {
      console.error('Failed to fetch blockchain state:', err);
      setError(err.message);
    }
  };

  // Check blockchain health
  const checkHealth = async () => {
    try {
      const health = await getHealthCheck();
      setIsConnected(health.status === 'healthy');
      setLoading(false);
      return health.status === 'healthy';
    } catch (err) {
      console.error('Blockchain health check failed:', err);
      setIsConnected(false);
      setLoading(false);
      return false;
    }
  };

  // Initialize on mount
  useEffect(() => {
    checkHealth();
    fetchBlockchainState();

    // Poll blockchain state every 5 seconds
    const interval = setInterval(fetchBlockchainState, 5000);

    return () => clearInterval(interval);
  }, []);

  // Set user address from localStorage or MetaMask
  useEffect(() => {
    const savedAddress = localStorage.getItem('userAddress');
    if (savedAddress) {
      setUserAddress(savedAddress);
    }
  }, []);

  const setAddress = (address) => {
    setUserAddress(address);
    localStorage.setItem('userAddress', address);
  };

  const value = {
    userAddress,
    setAddress,
    blockchainState,
    isConnected,
    loading,
    error,
    refreshState: fetchBlockchainState,
    checkHealth
  };

  return (
    <BlockchainContext.Provider value={value}>
      {children}
    </BlockchainContext.Provider>
  );
};

export const useBlockchain = () => {
  const context = useContext(BlockchainContext);
  if (!context) {
    throw new Error('useBlockchain must be used within BlockchainProvider');
  }
  return context;
};
