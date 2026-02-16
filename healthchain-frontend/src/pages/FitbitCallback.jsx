import React, { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Container, Alert, Spinner } from 'react-bootstrap';
import FitbitService from '../services/FitbitService';
import { useAuth } from '../contexts/AuthContext';

const FitbitCallback = () => {
  const [status, setStatus] = useState('processing');
  const [error, setError] = useState('');
  const navigate = useNavigate();
  const location = useLocation();
  const { user, updateUser } = useAuth();

  useEffect(() => {
    const processAuthCode = async () => {
      try {
        // Get the authorization code from URL query parameters
        const params = new URLSearchParams(location.search);
        const code = params.get('code');
        
        if (!code) {
          setStatus('error');
          setError('No authorization code found in the URL');
          return;
        }
        
        // Exchange the code for an access token
        await FitbitService.exchangeCodeForToken(code);
        
        // Get user profile to confirm connection
        const profile = await FitbitService.getUserProfile();
        
        // Update user with connected device info
        if (user) {
          const fitnessDevices = user.fitnessDevices || [];
          if (!fitnessDevices.includes('Fitbit')) {
            fitnessDevices.push('Fitbit');
            
            // Update user in context and localStorage
            const updatedUser = {
              ...user,
              fitnessDevices,
              fitbitUserId: profile.user.encodedId,
              fitbitConnected: true
            };
            
            updateUser(updatedUser);
          }
        }
        
        setStatus('success');
        
        // Redirect back to dashboard after a short delay
        setTimeout(() => {
          navigate('/patient-dashboard');
        }, 2000);
      } catch (err) {
        console.error('Error processing Fitbit authorization:', err);
        setStatus('error');
        setError(err.message || 'Failed to connect Fitbit account');
      }
    };
    
    processAuthCode();
  }, [location, navigate, user, updateUser]);

  return (
    <Container className="py-5 text-center">
      {status === 'processing' && (
        <div>
          <Spinner animation="border" variant="primary" className="mb-3" />
          <h3>Connecting your Fitbit account...</h3>
          <p className="text-muted">Please wait while we securely link your account.</p>
        </div>
      )}
      
      {status === 'success' && (
        <Alert variant="success">
          <h3>Fitbit Connected Successfully!</h3>
          <p>Your Fitbit account has been successfully connected to HealthChain.</p>
          <p>You will be redirected to your dashboard shortly...</p>
        </Alert>
      )}
      
      {status === 'error' && (
        <Alert variant="danger">
          <h3>Connection Failed</h3>
          <p>{error || 'There was an error connecting your Fitbit account.'}</p>
          <p>Please try again or contact support if the problem persists.</p>
        </Alert>
      )}
    </Container>
  );
};

export default FitbitCallback;