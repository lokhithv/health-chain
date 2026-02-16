import React, { useState } from "react";
import { Card, Button, Alert, Badge, Modal, Form } from "react-bootstrap";
import { useWeb3 } from "../contexts/Web3Context";

const MetaMaskConnector = () => {
  const {
    account,
    isConnected,
    chainId,
    balance,
    isLoading,
    error,
    connectWallet,
    disconnectWallet,
    switchNetwork,
    formatAddress,
    isCorrectNetwork,
    isMetaMaskInstalled,
  } = useWeb3();

  const [showNetworkModal, setShowNetworkModal] = useState(false);
  const [showAccountModal, setShowAccountModal] = useState(false);

  const handleConnect = async () => {
    if (!isMetaMaskInstalled()) {
      alert("MetaMask is not installed. Please install MetaMask to continue.");
      window.open("https://metamask.io/download/", "_blank");
      return;
    }
    await connectWallet();
  };

  const handleSwitchToLocalhost = async () => {
    await switchNetwork(10); // Quorum dev mode chain ID
    setShowNetworkModal(false);
  };

  const addHardhatNetwork = async () => {
    if (!window.ethereum) return;

    try {
      await window.ethereum.request({
        method: "wallet_addEthereumChain",
        params: [
          {
            chainId: "0xa", // 10 in hex (Quorum dev mode)
            chainName: "HealthChain Quorum",
            nativeCurrency: {
              name: "Ethereum",
              symbol: "ETH",
              decimals: 18,
            },
            rpcUrls: ["http://localhost:8000"],
            blockExplorerUrls: null,
          },
        ],
      });
    } catch (error) {
      console.error("Failed to add Quorum network:", error);
    }
  };

  const getNetworkName = (chainId) => {
    switch (chainId) {
      case 1:
        return "Ethereum Mainnet";
      case 5:
        return "Goerli Testnet";
      case 11155111:
        return "Sepolia Testnet";
      case 10:
        return "HealthChain Quorum";
      case 1337:
        return "Hardhat Localhost";
      default:
        return `Unknown (${chainId})`;
    }
  };

  const getNetworkBadge = () => {
    if (!chainId) return <Badge bg="secondary">No Network</Badge>;

    if (isCorrectNetwork()) {
      return <Badge bg="success">✓ {getNetworkName(chainId)}</Badge>;
    } else {
      return <Badge bg="warning">⚠ {getNetworkName(chainId)}</Badge>;
    }
  };

  return (
    <>
      <Card className="mb-4">
        <Card.Header>
          <h5 className="mb-0">🦊 MetaMask Wallet Connection</h5>
        </Card.Header>
        <Card.Body>
          {!isMetaMaskInstalled() && (
            <Alert variant="warning">
              <strong>MetaMask Not Detected!</strong>
              <br />
              Please install MetaMask to connect your wallet.
              <br />
              <Button
                variant="outline-primary"
                size="sm"
                className="mt-2"
                onClick={() =>
                  window.open("https://metamask.io/download/", "_blank")
                }
              >
                Install MetaMask
              </Button>
            </Alert>
          )}

          {error && (
            <Alert variant="danger">
              <strong>Connection Error:</strong> {error}
            </Alert>
          )}

          {!isConnected ? (
            <div className="text-center">
              <p>
                Connect your MetaMask wallet to interact with HealthChain smart
                contracts.
              </p>
              <Button
                variant="primary"
                onClick={handleConnect}
                disabled={isLoading || !isMetaMaskInstalled()}
                size="lg"
              >
                {isLoading ? "Connecting..." : "Connect MetaMask Wallet"}
              </Button>
            </div>
          ) : (
            <div>
              <div className="row mb-3">
                <div className="col-md-6">
                  <strong>Account:</strong>
                  <br />
                  <code>{formatAddress(account)}</code>
                  <Button
                    variant="outline-info"
                    size="sm"
                    className="ms-2"
                    onClick={() => setShowAccountModal(true)}
                  >
                    View Full
                  </Button>
                </div>
                <div className="col-md-6">
                  <strong>Balance:</strong>
                  <br />
                  <span className="text-success">
                    {parseFloat(balance).toFixed(4)} ETH
                  </span>
                </div>
              </div>

              <div className="row mb-3">
                <div className="col-md-6">
                  <strong>Network:</strong>
                  <br />
                  {getNetworkBadge()}
                  {!isCorrectNetwork() && (
                    <Button
                      variant="outline-warning"
                      size="sm"
                      className="ms-2"
                      onClick={() => setShowNetworkModal(true)}
                    >
                      Switch Network
                    </Button>
                  )}
                </div>
                <div className="col-md-6">
                  <strong>Status:</strong>
                  <br />
                  <Badge bg="success">✓ Connected</Badge>
                </div>
              </div>

              {!isCorrectNetwork() && (
                <Alert variant="warning" className="mb-3">
                  <strong>Wrong Network!</strong> Please switch to HealthChain
                  Quorum (Chain ID: 10) to interact with your deployed
                  contracts.
                </Alert>
              )}

              <div className="text-center">
                <Button variant="outline-secondary" onClick={disconnectWallet}>
                  Disconnect Wallet
                </Button>
              </div>
            </div>
          )}
        </Card.Body>
      </Card>

      {/* Network Switch Modal */}
      <Modal show={showNetworkModal} onHide={() => setShowNetworkModal(false)}>
        <Modal.Header closeButton>
          <Modal.Title>Switch to Quorum Network</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <p>
            To interact with HealthChain contracts, you need to switch to the
            HealthChain Quorum network.
          </p>

          <Alert variant="info">
            <strong>Network Details:</strong>
            <br />
            <strong>Name:</strong> HealthChain Quorum
            <br />
            <strong>RPC URL:</strong> http://localhost:8000
            <br />
            <strong>Chain ID:</strong> 10
            <br />
            <strong>Currency:</strong> ETH
          </Alert>

          <div className="d-grid gap-2">
            <Button variant="primary" onClick={handleSwitchToLocalhost}>
              Switch to HealthChain Quorum
            </Button>
            <Button variant="outline-secondary" onClick={addHardhatNetwork}>
              Add Quorum Network to MetaMask
            </Button>
          </div>
        </Modal.Body>
      </Modal>

      {/* Account Details Modal */}
      <Modal show={showAccountModal} onHide={() => setShowAccountModal(false)}>
        <Modal.Header closeButton>
          <Modal.Title>Account Details</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Form.Group className="mb-3">
            <Form.Label>
              <strong>Full Address:</strong>
            </Form.Label>
            <Form.Control
              type="text"
              value={account || ""}
              readOnly
              onClick={(e) => e.target.select()}
            />
            <Form.Text className="text-muted">
              Click to select and copy the address
            </Form.Text>
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>
              <strong>Balance:</strong>
            </Form.Label>
            <Form.Control
              type="text"
              value={`${parseFloat(balance).toFixed(18)} ETH`}
              readOnly
            />
          </Form.Group>

          <Form.Group className="mb-3">
            <Form.Label>
              <strong>Network:</strong>
            </Form.Label>
            <Form.Control
              type="text"
              value={getNetworkName(chainId)}
              readOnly
            />
          </Form.Group>
        </Modal.Body>
      </Modal>
    </>
  );
};

export default MetaMaskConnector;
