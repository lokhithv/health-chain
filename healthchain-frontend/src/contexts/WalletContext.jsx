import React, { createContext, useContext, useState, useEffect } from "react";
import { ethers } from "ethers";

const WalletContext = createContext();

export const useWallet = () => {
  const context = useContext(WalletContext);
  if (!context) {
    throw new Error("useWallet must be used within a WalletProvider");
  }
  return context;
};

export const WalletProvider = ({ children }) => {
  const [account, setAccount] = useState("");
  const [provider, setProvider] = useState(null);
  const [signer, setSigner] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [chainId, setChainId] = useState(null);
  const [balance, setBalance] = useState("0");
  const [isLoading, setIsLoading] = useState(false);

  // Format address for display
  const formatAddress = (address) => {
    if (!address) return "";
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
  };

  // Get balance
  const updateBalance = async () => {
    if (provider && account) {
      try {
        const balance = await provider.getBalance(account);
        setBalance(ethers.utils.formatEther(balance));
      } catch (error) {
        console.error("Error getting balance:", error);
      }
    }
  };

  // Check if wallet is already connected on page load
  useEffect(() => {
    checkConnection();

    // Listen for account changes
    if (window.ethereum) {
      window.ethereum.on("accountsChanged", handleAccountsChanged);
      window.ethereum.on("chainChanged", handleChainChanged);
    }

    return () => {
      if (window.ethereum) {
        window.ethereum.removeListener(
          "accountsChanged",
          handleAccountsChanged,
        );
        window.ethereum.removeListener("chainChanged", handleChainChanged);
      }
    };
  }, []);

  const checkConnection = async () => {
    setIsLoading(true);
    try {
      if (window.ethereum) {
        // Only check if MetaMask is available, don't auto-connect
        // User must explicitly click "Connect Wallet" button
        console.log("MetaMask detected, ready for manual connection");
      }
    } catch (error) {
      console.error("Error checking wallet availability:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const connectWallet = async () => {
    // Wait a moment for MetaMask to inject if page just loaded
    if (!window.ethereum) {
      await new Promise((resolve) => setTimeout(resolve, 1000));
    }

    if (!window.ethereum) {
      alert(
        "MetaMask is not installed! Please install MetaMask extension and refresh the page.",
      );
      window.open("https://metamask.io/download/", "_blank");
      return;
    }

    setIsConnecting(true);
    try {
      // Request account access - this will show MetaMask popup for account selection
      const accounts = await window.ethereum.request({
        method: "eth_requestAccounts",
      });

      if (accounts.length === 0) {
        throw new Error("No accounts selected");
      }

      const provider = new ethers.providers.Web3Provider(window.ethereum);
      const signer = provider.getSigner();
      const address = await signer.getAddress();
      const network = await provider.getNetwork();

      setProvider(provider);
      setSigner(signer);
      setAccount(address);
      setChainId(network.chainId);
      setIsConnected(true);

      // Get balance
      await updateBalance();

      console.log("✓ Wallet connected:", address);
      console.log("Current network - Chain ID:", network.chainId, "Name:", network.name);

      // Check if on correct network
      if (Number(network.chainId) !== 10) {
        console.warn(`⚠ Wrong network! Current: ${network.chainId}, Expected: 10`);
        console.log("Attempting to switch to HealthChain Quorum...");
        await switchToQuorum();
      } else {
        console.log("✓ Already on correct network (Chain ID: 10)");
      }
    } catch (error) {
      console.error("Error connecting wallet:", error);
      alert("Error connecting wallet: " + error.message);
      setIsConnecting(false);
    } finally {
      setIsConnecting(false);
    }
  };

  const disconnectWallet = () => {
    setAccount("");
    setProvider(null);
    setSigner(null);
    setIsConnected(false);
    setChainId(null);
    setBalance("0");
  };

  const switchToQuorum = async () => {
    try {
      console.log("Attempting to switch to HealthChain Quorum (Chain ID: 10)...");
      
      // Try to switch to chain ID 10 (0xa)
      await window.ethereum.request({
        method: "wallet_switchEthereumChain",
        params: [{ chainId: "0xa" }], // 10 in hex
      });
      console.log("✓ Successfully switched to HealthChain Quorum (Chain ID: 10)");
      
      // Update state after successful switch
      const provider = new ethers.providers.Web3Provider(window.ethereum);
      const network = await provider.getNetwork();
      setChainId(network.chainId);
      
    } catch (switchError) {
      console.error("Switch error code:", switchError.code);
      
      // If the network doesn't exist (error code 4902), add it
      if (switchError.code === 4902) {
        try {
          console.log("Network not found in MetaMask, adding HealthChain Quorum...");
          await window.ethereum.request({
            method: "wallet_addEthereumChain",
            params: [
              {
                chainId: "0xa", // Chain ID 10 in hex
                chainName: "HealthChain Quorum",
                nativeCurrency: {
                  name: "ETH",
                  symbol: "ETH",
                  decimals: 18,
                },
                rpcUrls: ["http://localhost:8000"],
                blockExplorerUrls: [],
              },
            ],
          });
          console.log("✓ HealthChain Quorum network added successfully");
          
          // After adding, try to switch to it
          try {
            await window.ethereum.request({
              method: "wallet_switchEthereumChain",
              params: [{ chainId: "0xa" }],
            });
            console.log("✓ Successfully switched to newly added HealthChain Quorum");
            
            // Update state
            const provider = new ethers.providers.Web3Provider(window.ethereum);
            const network = await provider.getNetwork();
            setChainId(network.chainId);
          } catch (switchAfterAddError) {
            console.error("Error switching after adding network:", switchAfterAddError);
          }
        } catch (addError) {
          console.error("Error adding network:", addError);
          if (addError.code === 4001) {
            console.warn("User rejected adding the network");
          }
        }
      } else if (switchError.code === 4001) {
        console.warn("User rejected the network switch request");
      } else {
        console.error("Unexpected error switching network:", switchError);
      }
    }
  };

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
    console.log(`Chain changed event: ${chainId} (decimal: ${newChainId})`);
    setChainId(newChainId);
    
    if (newChainId !== 10) {
      console.warn(`⚠ Chain changed to wrong network: ${newChainId}. Expected: 10`);
    } else {
      console.log("✓ Chain changed to correct network (Chain ID: 10)");
    }
    
    // Reload the page to reset the dapp state
    window.location.reload();
  };

  // Get user address mapping for testing (maps wallet addresses to Google Fit user IDs)
  const getUserId = (walletAddress) => {
    const addressMapping = {
      "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266": "google-fit-user-1", // Account 1 (John Doe)
      "0x70997970C51812dc3A010C7d01b50e0d17dc79C8": "google-fit-user-2", // Account 2 (Jane Smith)
      "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC": "google-fit-user-1", // Account 3 (John Doe - backup)
    };

    return addressMapping[walletAddress] || "google-fit-user-1"; // Default fallback
  };

  const value = {
    account,
    provider,
    signer,
    isConnected,
    isConnecting,
    chainId,
    balance,
    isLoading,
    connectWallet,
    disconnectWallet,
    switchToQuorum,
    formatAddress,
    getUserId,
  };

  return (
    <WalletContext.Provider value={value}>{children}</WalletContext.Provider>
  );
};
