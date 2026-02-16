import { useRabby } from '../contexts/Web3ModalContext';

const RabbyButton = () => {
  const { isConnected, account, connectWallet, disconnectWallet, formatAddress, error } = useRabby();

  if (isConnected) {
    return (
      <div className="wallet-connection">
        <div className="d-flex align-items-center gap-2">
          <div className="wallet-info">
            <small className="text-muted d-block">Connected</small>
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
        title="Connect Rabby Wallet - Install from Chrome Web Store if not already installed"
      >
        Connect Rabby Wallet
      </button>
      {error && (
        <div className="mt-2">
          <small className="text-danger d-block">{error}</small>
          {error.includes('No wallet detected') && (
            <small className="text-muted d-block mt-1">
              <a href="https://chromewebstore.google.com/detail/rabby-wallet/acmacodkjbdgmbmfginbmjgeakingkfb" target="_blank" rel="noopener noreferrer">
                Install Rabby Wallet →
              </a>
            </small>
          )}
        </div>
      )}
    </div>
  );
};

export default RabbyButton;
