import React, { useState, useEffect } from 'react'
import { ethers } from 'ethers'
import { 
  Card, 
  Button, 
  Badge, 
  Form, 
  Row, 
  Col, 
  Alert, 
  Modal, 
  Table,
  Spinner,
  Tooltip,
  OverlayTrigger
} from 'react-bootstrap'
import { 
  FaHandshake, 
  FaBan, 
  FaEye, 
  FaClock, 
  FaCheckCircle, 
  FaTimesCircle,
  FaSearch,
  FaInfoCircle,
  FaShieldAlt,
  FaExclamationTriangle,
  FaUserCheck,
  FaUserTimes
} from 'react-icons/fa'
import { motion } from 'framer-motion'
import { useContracts } from '../contexts/ContractsContext'
import { useRabby } from '../contexts/Web3ModalContext'

const ConsentManagement = ({ userType = 'patient' }) => {
  const { 
    grantHealthDataConsent, 
    revokeHealthDataConsent, 
    checkHealthDataConsent,
    getHealthRecordMetadata,
    healthDataRegistryService,
    account,
    isConnected 
  } = useContracts()
  const { } = useRabby()

  const [consentForm, setConsentForm] = useState({
    recordId: '',
    insurerAddress: '',
    expiryDays: 30,
    scope: 'underwrite'
  })

  const [verifyForm, setVerifyForm] = useState({
    patientAddress: '',
    recordId: ''
  })

  const [loading, setLoading] = useState({
    grant: false,
    revoke: false,
    check: false,
    verify: false
  })

  const [consentStatus, setConsentStatus] = useState(null)
  const [consentHistory, setConsentHistory] = useState([])
  const [showVerifyModal, setShowVerifyModal] = useState(false)
  const [showGrantModal, setShowGrantModal] = useState(false)
  const [alertMessage, setAlertMessage] = useState({ show: false, variant: '', message: '' })

  // Sample data for demonstration
  const [sampleRecords] = useState([
    { id: 'DOC-2024-001', type: 'Medical Report', date: '2024-01-15', status: 'verified' },
    { id: 'DOC-2024-002', type: 'Lab Results', date: '2024-01-12', status: 'verified' },
    { id: 'DOC-2024-003', type: 'Prescription', date: '2024-01-10', status: 'pending' }
  ])

  const [sampleInsurers] = useState([
    { address: '0x1234567890123456789012345678901234567890', name: 'HealthGuard Insurance', verified: true },
    { address: '0x2345678901234567890123456789012345678901', name: 'MediCare Plus', verified: true },
    { address: '0x3456789012345678901234567890123456789012', name: 'SecureHealth', verified: false }
  ])

  const showAlert = (variant, message) => {
    setAlertMessage({ show: true, variant, message })
    setTimeout(() => setAlertMessage({ show: false, variant: '', message: '' }), 5000)
  }

  const handleGrantConsent = async () => {
    if (!isConnected || !account) {
      showAlert('warning', 'Please connect your wallet first')
      return
    }

    if (!consentForm.recordId || !consentForm.insurerAddress) {
      showAlert('danger', 'Please fill in all required fields')
      return
    }

    try {
      setLoading({ ...loading, grant: true })
      showAlert('info', 'Granting consent on blockchain... Please confirm transaction')

      const result = await grantHealthDataConsent({
        recordId: consentForm.recordId,
        insurerAddress: consentForm.insurerAddress,
        expiryDays: Number(consentForm.expiryDays) || 0,
        scope: consentForm.scope || 'underwrite'
      })

      showAlert('success', `Consent granted successfully! Transaction: ${result.transactionHash.slice(0, 10)}...`)
      
      // Reset form
      setConsentForm({
        recordId: '',
        insurerAddress: '',
        expiryDays: 30,
        scope: 'underwrite'
      })
      setShowGrantModal(false)

      // Refresh consent status
      await checkCurrentConsent()
    } catch (error) {
      console.error('Grant consent error:', error)
      showAlert('danger', `Failed to grant consent: ${error.message}`)
    } finally {
      setLoading({ ...loading, grant: false })
    }
  }

  const handleRevokeConsent = async () => {
    if (!isConnected || !account) {
      showAlert('warning', 'Please connect your wallet first')
      return
    }

    if (!consentForm.recordId || !consentForm.insurerAddress) {
      showAlert('danger', 'Please fill in all required fields')
      return
    }

    try {
      setLoading({ ...loading, revoke: true })
      showAlert('info', 'Revoking consent on blockchain... Please confirm transaction')

      const result = await revokeHealthDataConsent({
        recordId: consentForm.recordId,
        insurerAddress: consentForm.insurerAddress
      })

      showAlert('success', `Consent revoked successfully! Transaction: ${result.transactionHash.slice(0, 10)}...`)
      
      // Reset form
      setConsentForm({
        recordId: '',
        insurerAddress: '',
        expiryDays: 30,
        scope: 'underwrite'
      })

      // Refresh consent status
      await checkCurrentConsent()
    } catch (error) {
      console.error('Revoke consent error:', error)
      showAlert('danger', `Failed to revoke consent: ${error.message}`)
    } finally {
      setLoading({ ...loading, revoke: false })
    }
  }

  const handleCheckConsent = async () => {
    if (!isConnected || !account) {
      showAlert('warning', 'Please connect your wallet first')
      return
    }

    if (!consentForm.recordId || !consentForm.insurerAddress) {
      showAlert('danger', 'Please fill in all required fields')
      return
    }

    try {
      setLoading({ ...loading, check: true })
      showAlert('info', 'Checking consent status on blockchain...')

      const patientAddress = userType === 'patient' ? account : verifyForm.patientAddress || account
      const status = await checkHealthDataConsent({
        patientAddress,
        insurerAddress: consentForm.insurerAddress,
        recordId: consentForm.recordId
      })

      setConsentStatus(status)
      
      if (status.allowed) {
        showAlert('success', 'Consent is active and valid!')
      } else {
        showAlert('warning', 'No active consent found')
      }
    } catch (error) {
      console.error('Check consent error:', error)
      showAlert('danger', `Failed to check consent: ${error.message}`)
    } finally {
      setLoading({ ...loading, check: false })
    }
  }

  const handleVerifyConsent = async () => {
    if (!isConnected || !account) {
      showAlert('warning', 'Please connect your wallet first')
      return
    }

    if (!verifyForm.patientAddress || !verifyForm.recordId) {
      showAlert('danger', 'Please fill in all required fields')
      return
    }

    try {
      setLoading({ ...loading, verify: true })
      showAlert('info', 'Verifying patient consent on blockchain...')

      const status = await checkHealthDataConsent({
        patientAddress: verifyForm.patientAddress,
        insurerAddress: account,
        recordId: verifyForm.recordId
      })

      setConsentStatus(status)
      
      if (status.allowed) {
        showAlert('success', 'Patient consent verified! You have access to this record.')
      } else {
        showAlert('warning', 'No valid consent found for this record.')
      }
    } catch (error) {
      console.error('Verify consent error:', error)
      showAlert('danger', `Failed to verify consent: ${error.message}`)
    } finally {
      setLoading({ ...loading, verify: false })
    }
  }

  const checkCurrentConsent = async () => {
    // This would typically fetch current consent status from blockchain
    // For now, using sample data
    setConsentHistory([
      {
        recordId: 'DOC-2024-001',
        insurer: 'HealthGuard Insurance',
        insurerAddress: '0x1234567890123456789012345678901234567890',
        granted: '2024-01-15',
        expiry: '2024-02-15',
        scope: 'underwrite',
        status: 'active'
      },
      {
        recordId: 'DOC-2024-002',
        insurer: 'MediCare Plus',
        insurerAddress: '0x2345678901234567890123456789012345678901',
        granted: '2024-01-12',
        expiry: '2024-02-12',
        scope: 'claims',
        status: 'active'
      }
    ])
  }

  useEffect(() => {
    if (isConnected && account) {
      checkCurrentConsent()
    }
  }, [isConnected, account])

  const getStatusBadge = (status) => {
    switch (status) {
      case 'active':
        return <Badge bg="success"><FaCheckCircle className="me-1" />Active</Badge>
      case 'expired':
        return <Badge bg="warning"><FaClock className="me-1" />Expired</Badge>
      case 'revoked':
        return <Badge bg="danger"><FaTimesCircle className="me-1" />Revoked</Badge>
      default:
        return <Badge bg="secondary">Unknown</Badge>
    }
  }

  const getScopeBadge = (scope) => {
    const variants = {
      'underwrite': 'primary',
      'claims': 'info',
      'billing': 'warning',
      'full': 'danger'
    }
    return <Badge bg={variants[scope] || 'secondary'}>{scope}</Badge>
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      {/* Alert */}
      {alertMessage.show && (
        <Alert 
          variant={alertMessage.variant} 
          dismissible 
          onClose={() => setAlertMessage({ show: false, variant: '', message: '' })}
          className="mb-4"
        >
          {alertMessage.message}
        </Alert>
      )}

      {/* Wallet Connection */}
      {!isConnected && (
        <Card className="mb-4 border-warning">
          <Card.Body className="text-center">
            <FaExclamationTriangle className="display-4 text-warning mb-3" />
            <h5>Wallet Required</h5>
            <p className="text-muted">Connect your wallet to manage consent on the blockchain</p>
            <Button className="btn-gradient-primary" onClick={connectWallet}>
              Connect Wallet
            </Button>
          </Card.Body>
        </Card>
      )}

      {isConnected && (
        <>
          {/* Patient View */}
          {userType === 'patient' && (
            <>
              {/* Quick Actions */}
              <Row className="mb-4">
                <Col md={4}>
                  <Card className="h-100 border-success">
                    <Card.Body className="text-center">
                      <FaHandshake className="display-4 text-success mb-3" />
                      <h5>Grant Consent</h5>
                      <p className="text-muted">Allow insurers to access your medical records</p>
                      <Button 
                        className="btn-gradient-success"
                        onClick={() => setShowGrantModal(true)}
                      >
                        Grant New Consent
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
                <Col md={4}>
                  <Card className="h-100 border-danger">
                    <Card.Body className="text-center">
                      <FaBan className="display-4 text-danger mb-3" />
                      <h5>Revoke Consent</h5>
                      <p className="text-muted">Remove access to your medical records</p>
                      <Button 
                        variant="outline-danger"
                        onClick={() => setConsentForm({ ...consentForm, recordId: '', insurerAddress: '' })}
                      >
                        Revoke Access
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
                <Col md={4}>
                  <Card className="h-100 border-info">
                    <Card.Body className="text-center">
                      <FaEye className="display-4 text-info mb-3" />
                      <h5>Check Status</h5>
                      <p className="text-muted">View your current consent status</p>
                      <Button 
                        variant="outline-info"
                        onClick={handleCheckConsent}
                        disabled={loading.check}
                      >
                        {loading.check ? <Spinner size="sm" /> : <FaSearch className="me-1" />}
                        Check Consent
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
              </Row>

              {/* Consent Form */}
              <Card className="mb-4">
                <Card.Header>
                  <h5 className="mb-0">
                    <FaShieldAlt className="me-2" />
                    Consent Management
                  </h5>
                </Card.Header>
                <Card.Body>
                  <Form>
                    <Row>
                      <Col md={3}>
                        <Form.Group className="mb-3">
                          <Form.Label>Document Record ID</Form.Label>
                          <Form.Control
                            type="text"
                            placeholder="DOC-2024-001"
                            value={consentForm.recordId}
                            onChange={(e) => setConsentForm({ ...consentForm, recordId: e.target.value })}
                          />
                          <Form.Text className="text-muted">
                            Use your document ID from uploads
                          </Form.Text>
                        </Form.Group>
                      </Col>
                      <Col md={3}>
                        <Form.Group className="mb-3">
                          <Form.Label>Insurer Address</Form.Label>
                          <Form.Control
                            type="text"
                            placeholder="0x..."
                            value={consentForm.insurerAddress}
                            onChange={(e) => setConsentForm({ ...consentForm, insurerAddress: e.target.value })}
                          />
                        </Form.Group>
                      </Col>
                      <Col md={2}>
                        <Form.Group className="mb-3">
                          <Form.Label>Expiry (days)</Form.Label>
                          <Form.Control
                            type="number"
                            min="0"
                            value={consentForm.expiryDays}
                            onChange={(e) => setConsentForm({ ...consentForm, expiryDays: e.target.value })}
                          />
                          <Form.Text className="text-muted">0 = no expiry</Form.Text>
                        </Form.Group>
                      </Col>
                      <Col md={2}>
                        <Form.Group className="mb-3">
                          <Form.Label>Scope</Form.Label>
                          <Form.Select
                            value={consentForm.scope}
                            onChange={(e) => setConsentForm({ ...consentForm, scope: e.target.value })}
                          >
                            <option value="underwrite">Underwriting</option>
                            <option value="claims">Claims</option>
                            <option value="billing">Billing</option>
                            <option value="full">Full Access</option>
                          </Form.Select>
                        </Form.Group>
                      </Col>
                      <Col md={2}>
                        <Form.Group className="mb-3">
                          <Form.Label>&nbsp;</Form.Label>
                          <div className="d-grid gap-2">
                            <Button
                              className="btn-gradient-success"
                              onClick={handleGrantConsent}
                              disabled={loading.grant}
                            >
                              {loading.grant ? <Spinner size="sm" /> : <FaHandshake className="me-1" />}
                              Grant
                            </Button>
                            <Button
                              variant="outline-danger"
                              onClick={handleRevokeConsent}
                              disabled={loading.revoke}
                              size="sm"
                            >
                              {loading.revoke ? <Spinner size="sm" /> : <FaBan className="me-1" />}
                              Revoke
                            </Button>
                          </div>
                        </Form.Group>
                      </Col>
                    </Row>
                  </Form>
                </Card.Body>
              </Card>

              {/* Consent History */}
              <Card>
                <Card.Header>
                  <h5 className="mb-0">Your Consent History</h5>
                </Card.Header>
                <Card.Body>
                  {consentHistory.length > 0 ? (
                    <Table responsive hover>
                      <thead>
                        <tr>
                          <th>Record ID</th>
                          <th>Insurer</th>
                          <th>Granted</th>
                          <th>Expiry</th>
                          <th>Scope</th>
                          <th>Status</th>
                          <th>Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {consentHistory.map((consent, index) => (
                          <tr key={index}>
                            <td>
                              <code>{consent.recordId}</code>
                            </td>
                            <td>{consent.insurer}</td>
                            <td>{new Date(consent.granted).toLocaleDateString()}</td>
                            <td>
                              {consent.expiry === '0' ? 'Never' : new Date(consent.expiry).toLocaleDateString()}
                            </td>
                            <td>{getScopeBadge(consent.scope)}</td>
                            <td>{getStatusBadge(consent.status)}</td>
                            <td>
                              <div className="d-flex gap-1">
                                <Button size="sm" variant="outline-info">
                                  <FaEye />
                                </Button>
                                <Button size="sm" variant="outline-danger">
                                  <FaBan />
                                </Button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </Table>
                  ) : (
                    <div className="text-center py-4">
                      <FaShieldAlt className="display-4 text-muted mb-3" />
                      <p className="text-muted">No consent history found</p>
                      <small>Grant your first consent to see it here</small>
                    </div>
                  )}
                </Card.Body>
              </Card>
            </>
          )}

          {/* Insurer View */}
          {userType === 'insurer' && (
            <>
              {/* Quick Actions */}
              <Row className="mb-4">
                <Col md={6}>
                  <Card className="h-100 border-primary">
                    <Card.Body className="text-center">
                      <FaUserCheck className="display-4 text-primary mb-3" />
                      <h5>Verify Patient Consent</h5>
                      <p className="text-muted">Check if a patient has granted you access</p>
                      <Button 
                        className="btn-gradient-primary"
                        onClick={() => setShowVerifyModal(true)}
                      >
                        Verify Consent
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
                <Col md={6}>
                  <Card className="h-100 border-info">
                    <Card.Body className="text-center">
                      <FaSearch className="display-4 text-info mb-3" />
                      <h5>View Consents</h5>
                      <p className="text-muted">Browse all patient consents granted to you</p>
                      <Button 
                        variant="outline-info"
                        onClick={checkCurrentConsent}
                      >
                        View All Consents
                      </Button>
                    </Card.Body>
                  </Card>
                </Col>
              </Row>

              {/* Verification Form */}
              <Card className="mb-4">
                <Card.Header>
                  <h5 className="mb-0">
                    <FaUserCheck className="me-2" />
                    Patient Consent Verification
                  </h5>
                </Card.Header>
                <Card.Body>
                  <Form>
                    <Row>
                      <Col md={4}>
                        <Form.Group className="mb-3">
                          <Form.Label>Patient Wallet Address</Form.Label>
                          <Form.Control
                            type="text"
                            placeholder="0x..."
                            value={verifyForm.patientAddress}
                            onChange={(e) => setVerifyForm({ ...verifyForm, patientAddress: e.target.value })}
                          />
                        </Form.Group>
                      </Col>
                      <Col md={4}>
                        <Form.Group className="mb-3">
                          <Form.Label>Document Record ID</Form.Label>
                          <Form.Control
                            type="text"
                            placeholder="DOC-2024-001"
                            value={verifyForm.recordId}
                            onChange={(e) => setVerifyForm({ ...verifyForm, recordId: e.target.value })}
                          />
                        </Form.Group>
                      </Col>
                      <Col md={4}>
                        <Form.Group className="mb-3">
                          <Form.Label>&nbsp;</Form.Label>
                          <Button 
                            className="btn-gradient-primary w-100"
                            onClick={handleVerifyConsent}
                            disabled={loading.verify}
                          >
                            {loading.verify ? <Spinner size="sm" /> : <FaUserCheck className="me-1" />}
                            Verify Consent
                          </Button>
                        </Form.Group>
                      </Col>
                    </Row>
                  </Form>
                </Card.Body>
              </Card>

              {/* Consent Status Display */}
              {consentStatus && (
                <Card className={`mb-4 border-${consentStatus.allowed ? 'success' : 'warning'}`}>
                  <Card.Header>
                    <h5 className="mb-0">Verification Result</h5>
                  </Card.Header>
                  <Card.Body>
                    {consentStatus.allowed ? (
                      <Alert variant="success">
                        <FaCheckCircle className="me-2" />
                        <strong>Consent Verified!</strong> You have valid access to this patient's medical record.
                      </Alert>
                    ) : (
                      <Alert variant="warning">
                        <FaTimesCircle className="me-2" />
                        <strong>No Valid Consent</strong> This patient has not granted you access to this medical record.
                      </Alert>
                    )}
                    
                    {consentStatus.consent && (
                      <div className="mt-3">
                        <h6>Consent Details:</h6>
                        <Row>
                          <Col md={3}>
                            <strong>Expiry:</strong> {consentStatus.consent.expiry === 0 ? 'Never' : new Date(consentStatus.consent.expiry * 1000).toLocaleDateString()}
                          </Col>
                          <Col md={3}>
                            <strong>Scope:</strong> {getScopeBadge(ethers.toUtf8String(consentStatus.consent.scope))}
                          </Col>
                          <Col md={3}>
                            <strong>Exists:</strong> {consentStatus.consent.exists ? 'Yes' : 'No'}
                          </Col>
                          <Col md={3}>
                            <strong>Status:</strong> {getStatusBadge(consentStatus.allowed ? 'active' : 'inactive')}
                          </Col>
                        </Row>
                      </div>
                    )}
                  </Card.Body>
                </Card>
              )}

              {/* Granted Consents */}
              <Card>
                <Card.Header>
                  <h5 className="mb-0">Patient Consents Granted to You</h5>
                </Card.Header>
                <Card.Body>
                  {consentHistory.length > 0 ? (
                    <Table responsive hover>
                      <thead>
                        <tr>
                          <th>Patient Address</th>
                          <th>Record ID</th>
                          <th>Granted</th>
                          <th>Expiry</th>
                          <th>Scope</th>
                          <th>Status</th>
                          <th>Actions</th>
                        </tr>
                      </thead>
                      <tbody>
                        {consentHistory.map((consent, index) => (
                          <tr key={index}>
                            <td>
                              <code>{consent.patientAddress || '0x1234...5678'}</code>
                            </td>
                            <td>
                              <code>{consent.recordId}</code>
                            </td>
                            <td>{new Date(consent.granted).toLocaleDateString()}</td>
                            <td>
                              {consent.expiry === '0' ? 'Never' : new Date(consent.expiry).toLocaleDateString()}
                            </td>
                            <td>{getScopeBadge(consent.scope)}</td>
                            <td>{getStatusBadge(consent.status)}</td>
                            <td>
                              <div className="d-flex gap-1">
                                <Button size="sm" variant="outline-info">
                                  <FaEye />
                                </Button>
                                <Button size="sm" variant="outline-primary">
                                  <FaSearch />
                                </Button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </Table>
                  ) : (
                    <div className="text-center py-4">
                      <FaUserTimes className="display-4 text-muted mb-3" />
                      <p className="text-muted">No patient consents found</p>
                      <small>Patients will need to grant you access to their medical records</small>
                    </div>
                  )}
                </Card.Body>
              </Card>
            </>
          )}
        </>
      )}

      {/* Grant Consent Modal */}
      <Modal show={showGrantModal} onHide={() => setShowGrantModal(false)} size="lg">
        <Modal.Header closeButton>
          <Modal.Title>
            <FaHandshake className="me-2" />
            Grant New Consent
          </Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Alert variant="info">
            <FaInfoCircle className="me-2" />
            Granting consent allows insurers to access verified proofs of your medical documents on the blockchain. 
            Your actual documents remain private and encrypted off-chain.
          </Alert>
          
          <Form>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label>Select Document</Form.Label>
                  <Form.Select
                    value={consentForm.recordId}
                    onChange={(e) => setConsentForm({ ...consentForm, recordId: e.target.value })}
                  >
                    <option value="">Choose a document...</option>
                    {sampleRecords.map(record => (
                      <option key={record.id} value={record.id}>
                        {record.id} - {record.type} ({record.status})
                      </option>
                    ))}
                  </Form.Select>
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label>Select Insurer</Form.Label>
                  <Form.Select
                    value={consentForm.insurerAddress}
                    onChange={(e) => setConsentForm({ ...consentForm, insurerAddress: e.target.value })}
                  >
                    <option value="">Choose an insurer...</option>
                    {sampleInsurers.map(insurer => (
                      <option key={insurer.address} value={insurer.address}>
                        {insurer.name} {insurer.verified ? '✓' : '⚠'}
                      </option>
                    ))}
                  </Form.Select>
                </Form.Group>
              </Col>
            </Row>
            <Row>
              <Col md={4}>
                <Form.Group className="mb-3">
                  <Form.Label>Expiry (days)</Form.Label>
                  <Form.Control
                    type="number"
                    min="0"
                    value={consentForm.expiryDays}
                    onChange={(e) => setConsentForm({ ...consentForm, expiryDays: e.target.value })}
                  />
                  <Form.Text className="text-muted">0 = permanent access</Form.Text>
                </Form.Group>
              </Col>
              <Col md={4}>
                <Form.Group className="mb-3">
                  <Form.Label>Access Scope</Form.Label>
                  <Form.Select
                    value={consentForm.scope}
                    onChange={(e) => setConsentForm({ ...consentForm, scope: e.target.value })}
                  >
                    <option value="underwrite">Underwriting Only</option>
                    <option value="claims">Claims Processing</option>
                    <option value="billing">Billing & Payment</option>
                    <option value="full">Full Access</option>
                  </Form.Select>
                </Form.Group>
              </Col>
              <Col md={4}>
                <Form.Group className="mb-3">
                  <Form.Label>Quick Options</Form.Label>
                  <div className="d-grid gap-2">
                    <Button 
                      size="sm" 
                      variant="outline-primary"
                      onClick={() => setConsentForm({ ...consentForm, expiryDays: 30, scope: 'underwrite' })}
                    >
                      30 Days - Underwriting
                    </Button>
                    <Button 
                      size="sm" 
                      variant="outline-info"
                      onClick={() => setConsentForm({ ...consentForm, expiryDays: 0, scope: 'claims' })}
                    >
                      Permanent - Claims
                    </Button>
                  </div>
                </Form.Group>
              </Col>
            </Row>
          </Form>
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowGrantModal(false)}>
            Cancel
          </Button>
          <Button 
            className="btn-gradient-success"
            onClick={handleGrantConsent}
            disabled={loading.grant}
          >
            {loading.grant ? <Spinner size="sm" /> : <FaHandshake className="me-1" />}
            Grant Consent
          </Button>
        </Modal.Footer>
      </Modal>

      {/* Verify Consent Modal */}
      <Modal show={showVerifyModal} onHide={() => setShowVerifyModal(false)}>
        <Modal.Header closeButton>
          <Modal.Title>
            <FaUserCheck className="me-2" />
            Verify Patient Consent
          </Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Alert variant="info">
            <FaInfoCircle className="me-2" />
            Enter the patient's wallet address and document ID to verify if they have granted you access.
          </Alert>
          
          <Form>
            <Form.Group className="mb-3">
              <Form.Label>Patient Wallet Address</Form.Label>
              <Form.Control
                type="text"
                placeholder="0x..."
                value={verifyForm.patientAddress}
                onChange={(e) => setVerifyForm({ ...verifyForm, patientAddress: e.target.value })}
              />
            </Form.Group>
            <Form.Group className="mb-3">
              <Form.Label>Document Record ID</Form.Label>
              <Form.Control
                type="text"
                placeholder="DOC-2024-001"
                value={verifyForm.recordId}
                onChange={(e) => setVerifyForm({ ...verifyForm, recordId: e.target.value })}
              />
            </Form.Group>
          </Form>
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowVerifyModal(false)}>
            Cancel
          </Button>
          <Button 
            className="btn-gradient-primary"
            onClick={handleVerifyConsent}
            disabled={loading.verify}
          >
            {loading.verify ? <Spinner size="sm" /> : <FaUserCheck className="me-1" />}
            Verify Consent
          </Button>
        </Modal.Footer>
      </Modal>
    </motion.div>
  )
}

export default ConsentManagement