import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import { BlockchainProvider } from './contexts/BlockchainContext'
import { RabbyProvider } from './contexts/Web3ModalContext'
import { ContractsProvider } from './contexts/ContractsContext'
import ProtectedRoute from './components/ProtectedRoute'
import Navbar from './components/Navbar'
import Footer from './components/Footer'
import ErrorBoundary from './components/ErrorBoundary'

// Pages
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import PatientDashboard from './pages/PatientDashboard'
import InsurerDashboard from './pages/InsurerDashboard'
import AdminDashboard from './pages/AdminDashboard'
import DocumentVerification from './pages/DocumentVerification'
import FitbitCallback from './pages/FitbitCallback'
import IntegrationTest from './pages/IntegrationTest'

import './App.css'

function App() {
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Simulate app initialization
    const timer = setTimeout(() => setIsLoading(false), 500)
    return () => clearTimeout(timer)
  }, [])

  if (isLoading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading HealthChain...</p>
      </div>
    )
  }

  return (
    <ErrorBoundary>
      <Router>
        <AuthProvider>
          <RabbyProvider>
            <BlockchainProvider>
              <ContractsProvider>
                <div className="app-wrapper">
                  <Navbar />
                  <main className="app-main">
                    <Routes>
                      <Route path="/" element={<Landing />} />
                      <Route path="/login" element={<Login />} />
                      <Route path="/register" element={<Register />} />
                      <Route
                        path="/patient-dashboard"
                        element={
                          <ProtectedRoute requiredRole="patient">
                            <PatientDashboard />
                          </ProtectedRoute>
                        }
                      />
                      <Route
                        path="/insurer-dashboard"
                        element={
                          <ProtectedRoute requiredRole="insurer">
                            <InsurerDashboard />
                          </ProtectedRoute>
                        }
                      />
                      <Route
                        path="/admin-dashboard"
                        element={
                          <ProtectedRoute requiredRole="admin">
                            <AdminDashboard />
                          </ProtectedRoute>
                        }
                      />
                      <Route
                        path="/document-verification"
                        element={
                          <ProtectedRoute>
                            <DocumentVerification />
                          </ProtectedRoute>
                        }
                      />
                      <Route path="/fitbit-callback" element={<FitbitCallback />} />
                      <Route path="/integration-test" element={<IntegrationTest />} />
                      <Route path="*" element={<Navigate to="/" replace />} />
                    </Routes>
                  </main>
                  <Footer />
                </div>
              </ContractsProvider>
            </BlockchainProvider>
          </RabbyProvider>
        </AuthProvider>
      </Router>
    </ErrorBoundary>
  )
}

export default App
