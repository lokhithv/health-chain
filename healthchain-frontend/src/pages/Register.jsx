import React, { useState } from 'react'
import { Container, Row, Col, Form, Button, Alert, Card } from 'react-bootstrap'
import { Link, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { FaUser, FaEnvelope, FaLock, FaUserTag, FaUserPlus, FaEye, FaEyeSlash } from 'react-icons/fa'
import { useAuth } from '../contexts/AuthContext'

const Register = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirmPassword: '',
    role: 'patient',
    terms: false
  })
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  
  const { register } = useAuth()
  const navigate = useNavigate()

  const handleChange = (e) => {
    const value = e.target.type === 'checkbox' ? e.target.checked : e.target.value
    setFormData({
      ...formData,
      [e.target.name]: value
    })
    setError('') // Clear error when user starts typing
  }

  const validateForm = () => {
    if (!formData.name.trim()) {
      return 'Please enter your full name'
    }
    if (!formData.email.trim()) {
      return 'Please enter your email address'
    }
    if (!/\S+@\S+\.\S+/.test(formData.email)) {
      return 'Please enter a valid email address'
    }
    if (formData.password.length < 6) {
      return 'Password must be at least 6 characters long'
    }
    if (formData.password !== formData.confirmPassword) {
      return 'Passwords do not match'
    }
    if (!formData.terms) {
      return 'Please accept the Terms of Service and Privacy Policy'
    }
    return null
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setIsLoading(true)
    setError('')

    const validationError = validateForm()
    if (validationError) {
      setError(validationError)
      setIsLoading(false)
      return
    }

    try {
      const result = await register(formData)
      
      if (result.success) {
        // Redirect based on user role
        const dashboardPath = getDashboardPath(result.user.role)
        navigate(dashboardPath, { replace: true })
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

  const getRoleDescription = (role) => {
    const descriptions = {
      patient: 'Access your health data, submit claims, and earn wellness rewards',
      insurer: 'Manage policies, process claims, and analyze risk data',
      admin: 'System administration and platform management'
    }
    return descriptions[role] || ''
  }

  return (
    <Container className="py-5">
      <Row className="justify-content-center">
        <Col md={10} lg={8}>
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <Card className="form-custom shadow-lg">
              <Card.Body>
                <div className="text-center mb-4">
                  <h2 className="fw-bold text-primary">Join HealthChain</h2>
                  <p className="text-muted">Create your account and start your blockchain health insurance journey</p>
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
                          <FaUser className="me-1" />
                          Full Name
                        </Form.Label>
                        <Form.Control
                          type="text"
                          name="name"
                          value={formData.name}
                          onChange={handleChange}
                          placeholder="Enter your full name"
                          className="form-control-custom"
                          required
                        />
                      </Form.Group>
                    </Col>
                    <Col md={6} className="mb-3">
                      <Form.Group>
                        <Form.Label>
                          <FaEnvelope className="me-1" />
                          Email Address
                        </Form.Label>
                        <Form.Control
                          type="email"
                          name="email"
                          value={formData.email}
                          onChange={handleChange}
                          placeholder="Enter your email"
                          className="form-control-custom"
                          required
                        />
                      </Form.Group>
                    </Col>
                  </Row>

                  <Row>
                    <Col md={6} className="mb-3">
                      <Form.Group>
                        <Form.Label>
                          <FaLock className="me-1" />
                          Password
                        </Form.Label>
                        <div className="position-relative">
                          <Form.Control
                            type={showPassword ? 'text' : 'password'}
                            name="password"
                            value={formData.password}
                            onChange={handleChange}
                            placeholder="Enter your password"
                            className="form-control-custom"
                            required
                          />
                          <Button
                            variant="link"
                            className="position-absolute end-0 top-0 h-100"
                            onClick={() => setShowPassword(!showPassword)}
                            style={{ border: 'none', background: 'none' }}
                          >
                            {showPassword ? <FaEyeSlash /> : <FaEye />}
                          </Button>
                        </div>
                      </Form.Group>
                    </Col>
                    <Col md={6} className="mb-3">
                      <Form.Group>
                        <Form.Label>
                          <FaLock className="me-1" />
                          Confirm Password
                        </Form.Label>
                        <div className="position-relative">
                          <Form.Control
                            type={showConfirmPassword ? 'text' : 'password'}
                            name="confirmPassword"
                            value={formData.confirmPassword}
                            onChange={handleChange}
                            placeholder="Confirm your password"
                            className="form-control-custom"
                            required
                          />
                          <Button
                            variant="link"
                            className="position-absolute end-0 top-0 h-100"
                            onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                            style={{ border: 'none', background: 'none' }}
                          >
                            {showConfirmPassword ? <FaEyeSlash /> : <FaEye />}
                          </Button>
                        </div>
                      </Form.Group>
                    </Col>
                  </Row>

                  <Form.Group className="mb-3">
                    <Form.Label>
                      <FaUserTag className="me-1" />
                      Account Type
                    </Form.Label>
                    <Form.Select
                      name="role"
                      value={formData.role}
                      onChange={handleChange}
                      className="form-control-custom"
                      required
                    >
                      <option value="patient">Patient - Health Insurance Customer</option>
                      <option value="insurer">Insurance Provider - Healthcare Insurer</option>
                      <option value="admin">System Administrator - Platform Admin</option>
                    </Form.Select>
                    {formData.role && (
                      <Form.Text className="text-muted">
                        {getRoleDescription(formData.role)}
                      </Form.Text>
                    )}
                  </Form.Group>

                  <Form.Group className="mb-4">
                    <Form.Check
                      type="checkbox"
                      name="terms"
                      checked={formData.terms}
                      onChange={handleChange}
                      label={
                        <span>
                          I agree to the{' '}
                          <Link to="#" className="text-primary">Terms of Service</Link>
                          {' '}and{' '}
                          <Link to="#" className="text-primary">Privacy Policy</Link>
                        </span>
                      }
                      required
                    />
                  </Form.Group>

                  <Button
                    type="submit"
                    className="btn-gradient-primary w-100 py-2"
                    disabled={isLoading}
                  >
                    <FaUserPlus className="me-2" />
                    {isLoading ? (
                      <>
                        <span className="loading-spinner me-2"></span>
                        Creating Account...
                      </>
                    ) : (
                      'Create Account'
                    )}
                  </Button>
                </Form>

                <div className="text-center mt-4">
                  <p className="text-muted">
                    Already have an account?{' '}
                    <Link to="/login" className="text-primary fw-bold">
                      Sign In
                    </Link>
                  </p>
                </div>

                {/* Security Notice */}
                <div className="mt-4 p-3" style={{ backgroundColor: '#e3f2fd', borderRadius: '10px' }}>
                  <h6 className="text-center mb-2" style={{ color: '#0d47a1' }}>
                    🔐 Security Notice
                  </h6>
                  <small className="text-center d-block" style={{ color: '#1565c0' }}>
                    Your data is protected by blockchain technology and end-to-end encryption.
                    We never store your private keys or sensitive health data in plain text.
                  </small>
                </div>
              </Card.Body>
            </Card>
          </motion.div>
        </Col>
      </Row>
    </Container>
  )
}

export default Register
