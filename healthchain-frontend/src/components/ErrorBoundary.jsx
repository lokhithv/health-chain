import React from 'react';
import { Alert, Button, Card } from 'react-bootstrap';

class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null, errorInfo: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true };
  }

  componentDidCatch(error, errorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo);
    this.setState({
      error: error,
      errorInfo: errorInfo
    });
  }

  handleReload = () => {
    window.location.reload();
  };

  handleReset = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
  };

  render() {
    if (this.state.hasError) {
      return (
        <Card className="m-4">
          <Card.Header className="bg-danger text-white">
            <h5 className="mb-0">🚨 Application Error</h5>
          </Card.Header>
          <Card.Body>
            <Alert variant="danger">
              <Alert.Heading>Something went wrong!</Alert.Heading>
              <p>
                The integration test encountered an unexpected error. This might be due to:
              </p>
              <ul>
                <li>Network connectivity issues</li>
                <li>MetaMask connection problems</li>
                <li>Backend service unavailability</li>
                <li>Smart contract interaction errors</li>
              </ul>
            </Alert>

            {this.state.error && (
              <Alert variant="warning">
                <strong>Error Details:</strong>
                <pre className="mt-2" style={{ fontSize: '0.8em', maxHeight: '200px', overflow: 'auto' }}>
                  {this.state.error.toString()}
                </pre>
              </Alert>
            )}

            <div className="d-grid gap-2 d-md-flex justify-content-md-end">
              <Button variant="outline-primary" onClick={this.handleReset}>
                Try Again
              </Button>
              <Button variant="primary" onClick={this.handleReload}>
                Reload Page
              </Button>
            </div>

            <Alert variant="info" className="mt-3">
              <strong>Troubleshooting Tips:</strong>
              <ol>
                <li>Check that all services are running (Hardhat, Fitness API, Frontend)</li>
                <li>Verify MetaMask is connected to Hardhat Localhost network</li>
                <li>Ensure you have sufficient ETH balance in your account</li>
                <li>Try refreshing the page and reconnecting MetaMask</li>
              </ol>
            </Alert>
          </Card.Body>
        </Card>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
