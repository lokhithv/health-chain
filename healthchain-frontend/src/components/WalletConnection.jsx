import { useRabby } from "../contexts/Web3ModalContext";

const WalletConnection = () => {
  const { account, isConnected, chainId, formatAddress, getNetworkName, connectWallet, disconnectWallet } = useRabby();

  if (isConnected) {
    return (
      <div className="wallet-connection">
        <div className="d-flex align-items-center gap-2">
          <div className="wallet-info">
            <small className="text-muted d-block">
              {getNetworkName(chainId)}
            </small>
            <strong>{formatAddress(account)}</strong>
          </div>
          <button 
            className="btn btn-sm btn-outline-danger"
            onClick={disconnectWallet}
          >
            Disconnect
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="wallet-connection">
      <button 
        className="btn btn-primary"
        onClick={connectWallet}
      >
        Connect Rabby Wallet
      </button>
    </div>
  );
};

export default WalletConnection;
