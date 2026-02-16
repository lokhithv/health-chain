import React, { useState, useEffect } from 'react'
import { Container, Row, Col, Form, Button, Alert, Card } from 'react-bootstrap'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { motion } from 'framer-motion'
import { FaEnvelope, FaLock, FaUserTag, FaSignInAlt } from 'react-icons/fa'
import { useAuth } from '../contexts/AuthContext'

const Login = () => {
  const [formData, setFormData] = useState({
    name: '',
    password: '',
    role: 'patient'
  })
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [availableUsers, setAvailableUsers] = useState([])
  
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  
  const from = location.state?.from?.pathname || '/'

  // Fetch available users on component mount
  useEffect(() => {
    const fetchAvailableUsers = async () => {
      try {
        const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
        const response = await fetch(`${FITNESS_API_URL}/api/auth/users`)
        const result = await response.json()
        if (result.success) {
          setAvailableUsers(result.users)
        }
      } catch (error) {
        console.error('Failed to fetch available users:', error)
      }
    }
    
    fetchAvailableUsers()
  }, [])

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    })
    setError('') // Clear error when user starts typing
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setIsLoading(true)
    setError('')

    try {
      const result = await login(formData.name, formData.password, formData.role)
      
      if (result.success) {
        // Redirect based on user role
        const dashboardPath = getDashboardPath(result.user.role)
        navigate(from === '/' ? dashboardPath : from, { replace: true })
      } else {
        setError(result.error)
      }
    } catch (err) {
      setError('An unexpected error occurred. Please try again.')
    } finally {
      setIsLoading(false)
    }
  }

  const getDashboardPath = (role) => {
    switch (role) {
      case 'patient':
        return '/patient-dashboard'
      case 'insurer':
        return '/insurer-dashboard'
      case 'admin':
        return '/admin-dashboard'
      default:
        return '/'
    }
  }


  return (
    <Container className="py-5">
      <Row className="justify-content-center">
        <Col md={8} lg={6}>
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <Card className="form-custom shadow-lg">
              <Card.Body>
                <div className="text-center mb-4">
                  <h2 className="fw-bold text-primary">Welcome Back!</h2>
                  <p className="text-muted">Sign in to access your HealthChain dashboard</p>
                  {availableUsers.length > 0 && (
                    <div className="mt-3">
                      <small className="text-info">
                        <strong>Available Test Users:</strong> {availableUsers.map(u => u.name).join(', ')}
                      </small>
                    </div>
                  )}
                </div>

                {error && (
                  <Alert variant="danger" className="alert-custom">
                    {error}
                  </Alert>
                )}

                <Form onSubmit={handleSubmit}>
                  <Row>
                    <Col md={6} className="mb-3">
                      <Form.Group>
                        <Form.Label>
                          <FaEnvelope className="me-1" />
                          Full Name
                        </Form.Label>
                        <Form.Control
                          type="text"
                          name="name"
                          value={formData.name}
                          onChange={handleChange}
                          placeholder="Enter your full name (e.g., John Doe)"
                          className="form-control-custom"
                          required
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6} className="mb-3">
                      <Form.Group>
                        <Form.Label>
                          <FaLock className="me-1" />
                          Password
                        </Form.Label>
                        <Form.Control
                          type="password"
                          name="password"
                          value={formData.password}
                          onChange={handleChange}
                          placeholder="Enter your password"
                          className="form-control-custom"
                          required
                        />
                      </Form.Group>
                    </Col>
                  </Row>

                  <Form.Group className="mb-4">
                    <Form.Label>
                      <FaUserTag className="me-1" />
                      Role
                    </Form.Label>
                    <Form.Select
                      name="role"
                      value={formData.role}
                      onChange={handleChange}
                      className="form-control-custom"
                      required
                    >
                      <option value="patient">Patient</option>
                      <option value="insurer">Insurance Provider</option>
                      <option value="admin">System Administrator</option>
                    </Form.Select>
                  </Form.Group>

                  <Button
                    type="submit"
                    className="btn-gradient-primary w-100 py-2"
                    disabled={isLoading}
                  >
                    <FaSignInAlt className="me-2" />
                    {isLoading ? (
                      <>
                        <span className="loading-spinner me-2"></span>
                        Signing In...
                      </>
                    ) : (
                      'Sign In'
                    )}
                  </Button>
                </Form>


                <div className="text-center mt-4">
                  <p className="text-muted">
                    Don't have an account?{' '}
                    <Link to="/register" className="text-primary fw-bold">
                      Create Account
                    </Link>
                  </p>
                </div>
              </Card.Body>
            </Card>
          </motion.div>
        </Col>
      </Row>
    </Container>
  )
}

export default Login
