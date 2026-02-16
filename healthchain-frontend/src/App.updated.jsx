import React from 'react';
import { BlockchainProvider } from './contexts/BlockchainContext';
import { useBlockchainHealth } from './hooks/useBlockchain';
import PolicyManagement from './components/PolicyManagement';
import ClaimsManagement from './components/ClaimsManagement';
import FitnessTracking from './components/FitnessTracking';
import './App.css';

function AppContent() {
  const { isHealthy, loading } = useBlockchainHealth();

  if (loading) {
    return <div className="loading">Connecting to blockchain...</div>;
  }

  if (!isHealthy) {
    return (
      <div className="error-banner">
        <h2>⚠️ Blockchain Connection Failed</h2>
        <p>
          Unable to connect to the blockchain at{' '}
          {import.meta.env.VITE_API_BASE_URL}
        </p>
        <p>Please ensure the private blockchain is running:</p>
        <code>cd private-blockchain && docker-compose up -d</code>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>🏥 HealthChain - Private Blockchain</h1>
        <p>Decentralized Health Insurance Platform</p>
      </header>

      <main className="app-main">
        <div className="container">
          <div className="tabs">
            <input type="radio" id="tab1" name="tabs" defaultChecked />
            <label htmlFor="tab1">Policies</label>

            <input type="radio" id="tab2" name="tabs" />
            <label htmlFor="tab2">Claims</label>

            <input type="radio" id="tab3" name="tabs" />
            <label htmlFor="tab3">Fitness</label>

            <div className="tab-content">
              <div id="tab1-content">
                <PolicyManagement />
              </div>
              <div id="tab2-content">
                <ClaimsManagement />
              </div>
              <div id="tab3-content">
                <FitnessTracking />
              </div>
            </div>
          </div>
        </div>
      </main>

      <footer className="app-footer">
        <p>
          API: {import.meta.env.VITE_API_BASE_URL} | Status:{' '}
          <span className="status-indicator healthy">● Connected</span>
        </p>
      </footer>
    </div>
  );
}

export default function App() {
  return (
    <BlockchainProvider>
      <AppContent />
    </BlockchainProvider>
  );
}
