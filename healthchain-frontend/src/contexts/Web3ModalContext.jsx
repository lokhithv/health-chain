import { createContext, useContext, useState, useEffect } from 'react';
import { ethers } from 'ethers';

const RabbyContext = createContext();

export const useRabby = () => {
  const context = useContext(RabbyContext);
  if (!context) {
    throw new Error('useRabby must be used within a RabbyProvider');
  }
  return context;
};

export const RabbyProvider = ({ children }) => {
  const [account, setAccount] = useState('');
  const [provider, setProvider] = useState(null);
  const [signer, setSigner] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [chainId, setChainId] = useState(null);
  const [balance, setBalance] = useState('0');
  const [error, setError] = useState('');

  // Check if Rabby is installed
  const isRabbyInstalled = () => {
    return typeof window !== 'undefined' && (window.ethereum?.isRabby || window.rabby);
  };

  // Connect wallet
  const connectWallet = async () => {
    try {
      if (!window.ethereum) {
        setError('No wallet detected. Please install Rabby Wallet from Chrome Web Store.');
        return;
      }

      let accounts;
      try {
        accounts = await window.ethereum.request({
          method: 'eth_requestAccounts',
        });
      } catch (requestErr) {
        if (requestErr.code === 4001) {
          setError('Connection rejected. Please approve the connection in your wallet.');
        } else {
          setError(`Connection error: ${requestErr.message}`);
        }
        setIsConnected(false);
        return;
      }

      if (!accounts || accounts.length === 0) {
        setError('No accounts available. Please check your wallet.');
        setIsConnected(false);
        return;
      }

      const ethersProvider = new ethers.BrowserProvider(window.ethereum);
      const ethersSigner = await ethersProvider.getSigner();
      const network = await ethersProvider.getNetwork();

      setAccount(accounts[0]);
      setProvider(ethersProvider);
      setSigner(ethersSigner);
      setChainId(Number(network.chainId));
      setIsConnected(true);
      setError('');

      // Get balance
      const balance = await ethersProvider.getBalance(accounts[0]);
      setBalance(ethers.formatEther(balance));

      console.log('✓ Rabby Wallet connected:', accounts[0]);
      console.log('Chain ID:', network.chainId);

      // Check if on correct network
      if (Number(network.chainId) !== 10) {
        console.warn(`⚠ Wrong network! Current: ${network.chainId}, Expected: 10`);
        await switchToQuorum();
      }
    } catch (err) {
      console.error('Error connecting wallet:', err);
      setError(err.message || 'Failed to connect wallet');
      setIsConnected(false);
    }
  };

  // Disconnect wallet
  const disconnectWallet = () => {
    setAccount('');
    setProvider(null);
    setSigner(null);
    setIsConnected(false);
    setChainId(null);
    setBalance('0');
    setError('');
  };

  // Switch to HealthChain Quorum (Chain ID 10)
  const switchToQuorum = async () => {
    try {
      await window.ethereum.request({
        method: 'wallet_switchEthereumChain',
        params: [{ chainId: '0xa' }], // 10 in hex
      });
      console.log('✓ Switched to HealthChain Quorum');
      setChainId(10);
    } catch (switchError) {
      if (switchError.code === 4902) {
        // Network doesn't exist, add it
        try {
          await window.ethereum.request({
            method: 'wallet_addEthereumChain',
            params: [
              {
                chainId: '0xa',
                chainName: 'HealthChain Quorum',
                nativeCurrency: {
                  name: 'ETH',
                  symbol: 'ETH',
                  decimals: 18,
                },
                rpcUrls: ['http://localhost:8000'],
                blockExplorerUrls: [],
              },
            ],
          });
          console.log('✓ HealthChain Quorum network added');
          setChainId(10);
        } catch (addError) {
          console.error('Error adding network:', addError);
        }
      } else if (switchError.code !== 4001) {
        console.error('Error switching network:', switchError);
      }
    }
  };

  // Update balance
  const updateBalance = async () => {
    if (provider && account) {
      try {
        const balance = await provider.getBalance(account);
        setBalance(ethers.formatEther(balance));
      } catch (err) {
        console.error('Error getting balance:', err);
      }
    }
  };

  // Format address
  const formatAddress = (address) => {
    if (!address) return '';
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
  };

  // Get network name
  const getNetworkName = (chainId) => {
    switch (chainId) {
      case 10:
        return 'HealthChain Quorum';
      case 1:
        return 'Ethereum Mainnet';
      default:
        return `Chain ID: ${chainId}`;
    }
  };

  // Get user ID from wallet address
  const getUserId = (walletAddress) => {
    const addressMapping = {
      "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266": "google-fit-user-1",
      "0x70997970C51812dc3A010C7d01b50e0d17dc79C8": "google-fit-user-2",
      "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC": "google-fit-user-1",
    };
    return addressMapping[walletAddress] || "google-fit-user-1";
  };

  // Listen for account changes
  useEffect(() => {
    if (!window.ethereum) return;

    const handleAccountsChanged = (accounts) => {
      if (accounts.length === 0) {
        disconnectWallet();
      } else {
        setAccount(accounts[0]);
        updateBalance();
      }
    };

    const handleChainChanged = (chainId) => {
      const newChainId = parseInt(chainId, 16);
      setChainId(newChainId);
      console.log(`Chain changed to: ${newChainId}`);
    };

    window.ethereum.on('accountsChanged', handleAccountsChanged);
    window.ethereum.on('chainChanged', handleChainChanged);

    return () => {
      window.ethereum.removeListener('accountsChanged', handleAccountsChanged);
      window.ethereum.removeListener('chainChanged', handleChainChanged);
    };
  }, []);

  const value = {
    account,
    provider,
    signer,
    isConnected,
    chainId,
    balance,
    error,
    isRabbyInstalled,
    connectWallet,
    disconnectWallet,
    switchToQuorum,
    updateBalance,
    formatAddress,
    getNetworkName,
    getUserId,
  };

  return (
    <RabbyContext.Provider value={value}>
      {children}
    </RabbyContext.Provider>
  );
};
