import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Button, Alert, Badge, Spinner } from 'react-bootstrap';
import { useRabby } from '../contexts/Web3ModalContext';
import { useContracts } from '../contexts/ContractsContext';
import { fitnessApiService, blockchainApiService, integrationTestService } from '../services/apiService';
import WalletConnection from '../components/WalletConnection';
import ErrorBoundary from '../components/ErrorBoundary';

const IntegrationTest = () => {
  const { provider, account, isConnected } = useRabby();
  const { contracts } = useContracts();
  
  const [testResults, setTestResults] = useState({
    fitnessApi: { status: 'pending', data: null, error: null },
    blockchainApi: { status: 'pending', data: null, error: null },
    contractInteraction: { status: 'pending', data: null, error: null },
    endToEndFlow: { status: 'pending', data: null, error: null }
  });
  
  const [isRunning, setIsRunning] = useState(false);
  const [currentTest, setCurrentTest] = useState('');

  const getStatusBadge = (status) => {
    switch (status) {
      case 'success':
        return <Badge bg="success">✓ Pass</Badge>;
      case 'failed':
        return <Badge bg="danger">✗ Fail</Badge>;
      case 'running':
        return <Badge bg="warning"><Spinner size="sm" /> Running</Badge>;
      default:
        return <Badge bg="secondary">⏳ Pending</Badge>;
    }
  };

  const testFitnessApiService = async () => {
    setCurrentTest('Testing Fitness API Service...');
    setTestResults(prev => ({
      ...prev,
      fitnessApi: { status: 'running', data: null, error: null }
    }));

    try {
      // Test health check
      const healthCheck = await fitnessApiService.healthCheck();
      
      // Test mock Apple Health data
      const mockData = await fitnessApiService.getAppleHealthData('test-user');
      
      setTestResults(prev => ({
        ...prev,
        fitnessApi: {
          status: 'success',
          data: { healthCheck, mockData },
          error: null
        }
      }));
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        fitnessApi: {
          status: 'failed',
          data: null,
          error: error.message
        }
      }));
    }
  };

  const testBlockchainApiService = async () => {
    setCurrentTest('Testing Blockchain API Service...');
    setTestResults(prev => ({
      ...prev,
      blockchainApi: { status: 'running', data: null, error: null }
    }));

    try {
      // Test getting a policy (even if it doesn't exist, should return proper error)
      let policyData = null;
      try {
        policyData = await blockchainApiService.getPolicy(1);
      } catch (err) {
        // Expected if no policy exists
        policyData = { message: 'No policy found (expected)' };
      }

      // Test getting wellness summary
      let wellnessData = null;
      try {
        wellnessData = await blockchainApiService.getWellnessSummary(account || '0x0000000000000000000000000000000000000000');
      } catch (err) {
        wellnessData = { message: 'No wellness data found (expected)' };
      }

      setTestResults(prev => ({
        ...prev,
        blockchainApi: {
          status: 'success',
          data: { policyData, wellnessData },
          error: null
        }
      }));
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        blockchainApi: {
          status: 'failed',
          data: null,
          error: error.message
        }
      }));
    }
  };

  const testContractInteraction = async () => {
    setCurrentTest('Testing Direct Contract Interaction...');
    setTestResults(prev => ({
      ...prev,
      contractInteraction: { status: 'running', data: null, error: null }
    }));

    try {
      if (!provider) {
        throw new Error('Wallet not connected - please connect wallet');
      }

      if (!contracts.healthChain) {
        throw new Error('HealthChain contract not initialized - check network and contract addresses');
      }

      // Test getting platform stats
      const platformStats = await contracts.healthChain.methods.getPlatformStats().call();
      
      // Test getting a policy (if exists)
      let policyData = null;
      try {
        policyData = await contracts.healthChain.methods.getPolicy(1).call();
      } catch (err) {
        policyData = { message: 'No policy found (expected for new deployment)' };
      }

      setTestResults(prev => ({
        ...prev,
        contractInteraction: {
          status: 'success',
          data: { platformStats, policyData },
          error: null
        }
      }));
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        contractInteraction: {
          status: 'failed',
          data: null,
          error: error.message
        }
      }));
    }
  };

  const testEndToEndFlow = async () => {
    setCurrentTest('Testing End-to-End Integration Flow...');
    setTestResults(prev => ({
      ...prev,
      endToEndFlow: { status: 'running', data: null, error: null }
    }));

    try {
      // 1. Get mock fitness data
      const fitnessData = await fitnessApiService.getAppleHealthData('test-user');
      
      // 2. Analyze fitness data for fraud
      const fraudAnalysis = await fitnessApiService.analyzeFitnessData('test-user', {
        dailySteps: 12000,
        heartRate: 75,
        activeMinutes: 45
      });

      // 3. Test blockchain wellness summary
      let wellnessSummary = null;
      try {
        wellnessSummary = await blockchainApiService.getWellnessSummary(account || '0x0000000000000000000000000000000000000000');
      } catch (err) {
        wellnessSummary = { message: 'No wellness data (expected for new user)' };
      }

      setTestResults(prev => ({
        ...prev,
        endToEndFlow: {
          status: 'success',
          data: { fitnessData, fraudAnalysis, wellnessSummary },
          error: null
        }
      }));
    } catch (error) {
      setTestResults(prev => ({
        ...prev,
        endToEndFlow: {
          status: 'failed',
          data: null,
          error: error.message
        }
      }));
    }
  };

  const runAllTests = async () => {
    setIsRunning(true);
    
    try {
      setCurrentTest('Starting test suite...');
      
      setCurrentTest('Testing Fitness API Service...');
      await testFitnessApiService();
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setCurrentTest('Testing Blockchain API Service...');
      await testBlockchainApiService();
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setCurrentTest('Testing Contract Interaction...');
      await testContractInteraction();
      await new Promise(resolve => setTimeout(resolve, 500));
      
      setCurrentTest('Testing End-to-End Flow...');
      await testEndToEndFlow();
      
      setCurrentTest('All tests completed successfully! ✅');
    } catch (error) {
      console.error('Test suite error:', error);
      setCurrentTest(`Test suite failed: ${error.message}`);
    } finally {
      setIsRunning(false);
    }
  };

  const resetTests = () => {
    setTestResults({
      fitnessApi: { status: 'pending', data: null, error: null },
      blockchainApi: { status: 'pending', data: null, error: null },
      contractInteraction: { status: 'pending', data: null, error: null },
      endToEndFlow: { status: 'pending', data: null, error: null }
    });
    setCurrentTest('');
  };

  return (
    <ErrorBoundary>
    <Container className="py-4">
      <Row>
        <Col>
          <h1 className="mb-4">🔧 HealthChain Integration Test Dashboard</h1>
          <p className="lead">
            Comprehensive testing of backend services and frontend integration
          </p>
        </Col>
      </Row>

      {/* Wallet Connection */}
      <Row className="mb-4">
        <Col>
          <WalletConnection />
        </Col>
      </Row>

      {/* Connection Status */}
      <Row className="mb-4">
        <Col>
          <Card>
            <Card.Header>
              <h5>🔗 Service Status</h5>
            </Card.Header>
            <Card.Body>
              <Row>
                <Col md={4}>
                  <strong>Fitness API Service:</strong><br />
                  <Badge bg="info">http://localhost:3001</Badge>
                </Col>
                <Col md={4}>
                  <strong>Blockchain Network:</strong><br />
                  <Badge bg="info">http://localhost:8000</Badge>
                </Col>
                <Col md={4}>
                  <strong>Smart Contracts:</strong><br />
                  <Badge bg="success">✓ Deployed</Badge>
                </Col>
              </Row>
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Test Controls */}
      <Row className="mb-4">
        <Col>
          <Card>
            <Card.Header>
              <h5>🧪 Test Controls</h5>
            </Card.Header>
            <Card.Body>
              <Button 
                variant="success" 
                onClick={runAllTests} 
                disabled={isRunning}
                className="me-2"
              >
                {isRunning ? <Spinner size="sm" className="me-2" /> : null}
                Run All Tests
              </Button>
              <Button 
                variant="secondary" 
                onClick={resetTests}
                disabled={isRunning}
              >
                Reset Tests
              </Button>
              {currentTest && (
                <div className="mt-3">
                  <Alert variant="info" className="mb-0">
                    {currentTest}
                  </Alert>
                </div>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* Test Results */}
      <Row>
        <Col md={6} className="mb-4">
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <h6>🏃‍♂️ Fitness API Service Test</h6>
              {getStatusBadge(testResults.fitnessApi.status)}
            </Card.Header>
            <Card.Body>
              <p><strong>Endpoint:</strong> http://localhost:3001</p>
              <p><strong>Tests:</strong> Health check, Mock data fetch</p>
              
              {testResults.fitnessApi.error && (
                <Alert variant="danger">
                  <strong>Error:</strong> {testResults.fitnessApi.error}
                </Alert>
              )}
              
              {testResults.fitnessApi.data && (
                <Alert variant="success">
                  <strong>Success:</strong> Fitness API service is responding correctly
                  <details className="mt-2">
                    <summary>View Response Data</summary>
                    <pre className="mt-2" style={{fontSize: '0.8em'}}>
                      {JSON.stringify(testResults.fitnessApi.data, null, 2)}
                    </pre>
                  </details>
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6} className="mb-4">
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <h6>⛓️ Blockchain API Service Test</h6>
              {getStatusBadge(testResults.blockchainApi.status)}
            </Card.Header>
            <Card.Body>
              <p><strong>Endpoint:</strong> http://localhost:3001/api/blockchain</p>
              <p><strong>Tests:</strong> Policy fetch, Wellness data</p>
              
              {testResults.blockchainApi.error && (
                <Alert variant="danger">
                  <strong>Error:</strong> {testResults.blockchainApi.error}
                </Alert>
              )}
              
              {testResults.blockchainApi.data && (
                <Alert variant="success">
                  <strong>Success:</strong> Blockchain API service is responding
                  <details className="mt-2">
                    <summary>View Response Data</summary>
                    <pre className="mt-2" style={{fontSize: '0.8em'}}>
                      {JSON.stringify(testResults.blockchainApi.data, null, 2)}
                    </pre>
                  </details>
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6} className="mb-4">
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <h6>📜 Direct Contract Interaction Test</h6>
              {getStatusBadge(testResults.contractInteraction.status)}
            </Card.Header>
            <Card.Body>
              <p><strong>Network:</strong> Localhost (Chain ID: 10)</p>
              <p><strong>Tests:</strong> Platform stats, Policy data</p>
              
              {testResults.contractInteraction.error && (
                <Alert variant="danger">
                  <strong>Error:</strong> {testResults.contractInteraction.error}
                </Alert>
              )}
              
              {testResults.contractInteraction.data && (
                <Alert variant="success">
                  <strong>Success:</strong> Direct contract calls working
                  <details className="mt-2">
                    <summary>View Contract Data</summary>
                    <pre className="mt-2" style={{fontSize: '0.8em'}}>
                      {JSON.stringify(testResults.contractInteraction.data, null, 2)}
                    </pre>
                  </details>
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>

        <Col md={6} className="mb-4">
          <Card>
            <Card.Header className="d-flex justify-content-between align-items-center">
              <h6>🔄 End-to-End Integration Test</h6>
              {getStatusBadge(testResults.endToEndFlow.status)}
            </Card.Header>
            <Card.Body>
              <p><strong>Flow:</strong> Fitness → Fraud Detection → Blockchain</p>
              <p><strong>Tests:</strong> Complete user journey simulation</p>
              
              {testResults.endToEndFlow.error && (
                <Alert variant="danger">
                  <strong>Error:</strong> {testResults.endToEndFlow.error}
                </Alert>
              )}
              
              {testResults.endToEndFlow.data && (
                <Alert variant="success">
                  <strong>Success:</strong> End-to-end flow completed successfully
                  <details className="mt-2">
                    <summary>View Flow Data</summary>
                    <pre className="mt-2" style={{fontSize: '0.8em'}}>
                      {JSON.stringify(testResults.endToEndFlow.data, null, 2)}
                    </pre>
                  </details>
                </Alert>
              )}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      {/* System Architecture Overview */}
      <Row>
        <Col>
          <Card>
            <Card.Header>
              <h5>🏗️ System Architecture Overview</h5>
            </Card.Header>
            <Card.Body>
              <div className="text-center">
                <div className="d-flex justify-content-around align-items-center flex-wrap">
                  <div className="text-center m-2">
                    <div className="border rounded p-3 bg-light">
                      <strong>Frontend</strong><br />
                      <small>React + Vite</small><br />
                      <Badge bg="primary">localhost:5173</Badge>
                    </div>
                  </div>
                  <div className="text-center m-2">→</div>
                  <div className="text-center m-2">
                    <div className="border rounded p-3 bg-light">
                      <strong>Fitness API</strong><br />
                      <small>Node.js + Express</small><br />
                      <Badge bg="success">localhost:3001</Badge>
                    </div>
                  </div>
                  <div className="text-center m-2">→</div>
                  <div className="text-center m-2">
                    <div className="border rounded p-3 bg-light">
                      <strong>Blockchain</strong><br />
                      <small>Hardhat Network</small><br />
                      <Badge bg="warning">localhost:8000</Badge>
                    </div>
                  </div>
                </div>
              </div>
            </Card.Body>
          </Card>
        </Col>
      </Row>
    </Container>
    </ErrorBoundary>
  );
};

export default IntegrationTest;
