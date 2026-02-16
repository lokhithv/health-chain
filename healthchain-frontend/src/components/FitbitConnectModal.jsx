import React, { useState } from 'react';
import { Modal, Button, Alert } from 'react-bootstrap';
import { FaMobile, FaLink } from 'react-icons/fa';
import FitbitService from '../services/FitbitService';

const FitbitConnectModal = ({ show, onHide, onConnect }) => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleConnect = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Get the authorization URL from the Fitbit service
      const authUrl = FitbitService.getAuthorizationUrl();
      
      if (!authUrl) {
        throw new Error('Fitbit API credentials not configured');
      }
      
      // Redirect to Fitbit authorization page
      window.location.href = authUrl;
    } catch (err) {
      console.error('Error connecting to Fitbit:', err);
      setError(err.message || 'Failed to connect to Fitbit');
      setLoading(false);
    }
  };

  return (
    <Modal show={show} onHide={onHide} centered>
      <Modal.Header closeButton>
        <Modal.Title>
          <FaMobile className="me-2" /> Connect Fitbit Device
        </Modal.Title>
      </Modal.Header>
      <Modal.Body>
        <div className="text-center mb-4">
          <FaMobile className="display-1 text-primary mb-3" />
          <h5>Connect your Fitbit to HealthChain</h5>
          <p className="text-muted">
            Sync your fitness data to earn wellness rewards and verify insurance claims automatically.
          </p>
        </div>
        
        {error && (
          <Alert variant="danger">
            {error}
          </Alert>
        )}
        
        <div className="benefits-list mb-4">
          <h6>Benefits of connecting:</h6>
          <ul className="text-muted">
            <li>Automatic premium discounts for meeting fitness goals</li>
            <li>Faster claim processing with verified fitness data</li>
            <li>Earn wellness rewards for healthy activities</li>
            <li>Track your health score in real-time</li>
          </ul>
        </div>
        
        <div className="privacy-note mb-3">
          <small className="text-muted">
            <strong>Privacy Note:</strong> Your data is encrypted and only used for verifying wellness activities. 
            You control what data is shared with your insurance provider.
          </small>
        </div>
      </Modal.Body>
      <Modal.Footer>
        <Button variant="secondary" onClick={onHide}>
          Cancel
        </Button>
        <Button 
          className="btn-gradient-primary" 
          onClick={handleConnect} 
          disabled={loading}
        >
          {loading ? 'Connecting...' : (
            <>
              <FaLink className="me-2" />
              Connect Fitbit
            </>
          )}
        </Button>
      </Modal.Footer>
    </Modal>
  );
};

export default FitbitConnectModal;