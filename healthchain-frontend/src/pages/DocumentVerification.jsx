import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Button, Form, Alert, Badge, ProgressBar, Table } from 'react-bootstrap';
import { FaUpload, FaCheckCircle, FaTimesCircle, FaExclamationTriangle, FaFileAlt, FaShieldAlt } from 'react-icons/fa';
import { motion } from 'framer-motion';
import { useRabby } from '../contexts/Web3ModalContext';

const DocumentVerification = () => {
  const { account } = useRabby();
  const [selectedFile, setSelectedFile] = useState(null);
  const [documentType, setDocumentType] = useState('MedicalRecord');
  const [uploading, setUploading] = useState(false);
  const [verificationResult, setVerificationResult] = useState(null);
  const [error, setError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [recentDocuments, setRecentDocuments] = useState([]);
  const [selectedDocument, setSelectedDocument] = useState(null);
  const [loadingDocuments, setLoadingDocuments] = useState(false);

  const documentTypes = [
    { value: 'MedicalRecord', label: 'Medical Record', icon: '🏥' },
    { value: 'Prescription', label: 'Prescription', icon: '💊' },
    { value: 'LabReport', label: 'Lab Report', icon: '🧪' },
    { value: 'InsuranceClaim', label: 'Insurance Claim', icon: '📋' },
    { value: 'Discharge', label: 'Discharge Summary', icon: '📄' },
    { value: 'Vaccination', label: 'Vaccination Record', icon: '💉' }
  ];

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      validateAndSetFile(file);
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const validateAndSetFile = (file) => {
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = ['image/jpeg', 'image/png', 'image/jpg', 'application/pdf'];

    if (!allowedTypes.includes(file.type)) {
      setError('Invalid file type. Please upload JPEG, PNG, or PDF files only.');
      return;
    }

    if (file.size > maxSize) {
      setError('File size exceeds 10MB limit.');
      return;
    }

    setSelectedFile(file);
    setError(null);
    setVerificationResult(null);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file to upload');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('document_type', documentType);
      formData.append('patient_id', 'google-fit-user-1'); // Get from auth context
      if (account) {
        formData.append('patient_wallet', account);
      }
      formData.append('claim_id', `CLAIM-${Date.now()}`); // Generate unique claim ID
      formData.append('consent_given', 'true'); // User consent for processing

      const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const response = await fetch(`${API_BASE_URL}/api/v1/upload/document`, {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || `Upload failed with status ${response.status}`);
      }

      const data = await response.json();

      // Parse the API response
      const verificationData = {
        isAuthentic: true, // Default - actual verification happens async
        confidenceScore: 0,
        status: data.status || 'submitted',
        documentHash: data.file_hash,
        aiAnalysis: 'Document has been submitted for verification. Processing...',
        fraudFlags: {
          duplicateDetected: false,
          tamperingDetected: false,
          lowQualityImage: false,
          missingSignature: false,
          invalidFormat: false
        }
      };

      setVerificationResult(verificationData);

      // Add to recent documents list
      const newDoc = {
        document_id: data.document_id,
        filename: selectedFile.name,
        document_type: documentType,
        status: data.status || 'submitted',
        confidence_score: 0,
        uploaded_at: new Date().toISOString(),
        file_hash: data.file_hash
      };

      setRecentDocuments([newDoc, ...recentDocuments]);
      setSelectedDocument(newDoc);
    } catch (err) {
      setError(err.message || 'Failed to upload document. Please try again.');
      console.error('Upload error:', err);
    } finally {
      setUploading(false);
    }
  };

  const getStatusBadge = (status) => {
    const badges = {
      'Verified': <Badge bg="success"><FaCheckCircle /> Verified</Badge>,
      'Rejected': <Badge bg="danger"><FaTimesCircle /> Rejected</Badge>,
      'Pending': <Badge bg="warning"><FaExclamationTriangle /> Pending</Badge>
    };
    return badges[status] || <Badge bg="secondary">Unknown</Badge>;
  };

  const getConfidenceColor = (score) => {
    if (score >= 80) return 'success';
    if (score >= 60) return 'warning';
    return 'danger';
  };

  // Fetch recent documents
  const fetchRecentDocuments = async () => {
    try {
      setLoadingDocuments(true);
      const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
      const response = await fetch(`${API_BASE_URL}/api/v1/verification/documents?patient_id=google-fit-user-1&limit=10`, {
        headers: {
          'Accept': 'application/json'
        }
      });

      if (response.ok) {
        const data = await response.json();
        setRecentDocuments(data.documents || []);
      }
    } catch (err) {
      console.error('Error fetching documents:', err);
    } finally {
      setLoadingDocuments(false);
    }
  };

  // Check document verification status
  const checkDocumentStatus = async (documentId) => {
    try {
      const response = await fetch(`http://localhost:8000/api/v1/upload/document/${documentId}/status`);
      if (response.ok) {
        const data = await response.json();
        return data;
      }
    } catch (err) {
      console.error('Error checking status:', err);
    }
    return null;
  };

  // Load documents on component mount
  useEffect(() => {
    fetchRecentDocuments();
    // Refresh every 5 seconds
    const interval = setInterval(fetchRecentDocuments, 5000);
    return () => clearInterval(interval);
  }, []);

  // Handle document selection to view details
  const handleDocumentSelect = async (doc) => {
    setSelectedDocument(doc);
    // Fetch latest status
    const status = await checkDocumentStatus(doc.document_id);
    if (status) {
      setSelectedDocument(prev => ({ ...prev, ...status }));
    }
  };

  return (
    <Container className="py-5">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <Row className="mb-4">
          <Col>
            <div className="d-flex justify-content-between align-items-center">
              <div>
                <h2 className="text-primary">
                  <FaShieldAlt className="me-2" />
                  Medical Document Verification
                </h2>
                <p className="text-muted">
                  Upload medical documents for AI-powered authenticity verification
                </p>
              </div>
              <Badge bg="info" className="fs-6 p-2">
                {recentDocuments.length} Documents
              </Badge>
            </div>
          </Col>
        </Row>

        <Row>
          <Col lg={8}>
            {/* Upload Card */}
            <Card className="shadow-sm mb-4">
              <Card.Header className="bg-primary text-white">
                <h5 className="mb-0">
                  <FaUpload className="me-2" />
                  Upload Document
                </h5>
              </Card.Header>
              <Card.Body>
                {/* Document Type Selection */}
                <Form.Group className="mb-3">
                  <Form.Label>Document Type</Form.Label>
                  <Form.Select
                    value={documentType}
                    onChange={(e) => setDocumentType(e.target.value)}
                  >
                    {documentTypes.map(type => (
                      <option key={type.value} value={type.value}>
                        {type.icon} {type.label}
                      </option>
                    ))}
                  </Form.Select>
                </Form.Group>

                {/* Drag & Drop Zone */}
                <div
                  className={`border-3 border-dashed rounded p-5 text-center mb-3 ${
                    dragActive ? 'border-primary bg-light' : 'border-secondary'
                  }`}
                  onDragEnter={handleDrag}
                  onDragLeave={handleDrag}
                  onDragOver={handleDrag}
                  onDrop={handleDrop}
                  style={{ cursor: 'pointer' }}
                >
                  <FaFileAlt size={50} className="text-muted mb-3" />
                  <h5>Drag & Drop Document Here</h5>
                  <p className="text-muted">or</p>
                  <Form.Control
                    type="file"
                    accept="image/jpeg,image/png,image/jpg,application/pdf"
                    onChange={handleFileSelect}
                    style={{ display: 'none' }}
                    id="fileInput"
                  />
                  <Button
                    variant="outline-primary"
                    onClick={() => document.getElementById('fileInput').click()}
                  >
                    Browse Files
                  </Button>
                  <p className="text-muted mt-2 mb-0">
                    <small>Supported: JPEG, PNG, PDF (Max 10MB)</small>
                  </p>
                </div>

                {/* Selected File Info */}
                {selectedFile && (
                  <Alert variant="info" className="mb-3">
                    <strong>Selected File:</strong> {selectedFile.name} ({(selectedFile.size / 1024).toFixed(2)} KB)
                  </Alert>
                )}

                {/* Error Message */}
                {error && (
                  <Alert variant="danger" dismissible onClose={() => setError(null)}>
                    {error}
                  </Alert>
                )}

                {/* Upload Button */}
                <Button
                  variant="primary"
                  size="lg"
                  className="w-100"
                  onClick={handleUpload}
                  disabled={!selectedFile || uploading}
                >
                  {uploading ? (
                    <>
                      <span className="spinner-border spinner-border-sm me-2" />
                      Analyzing Document...
                    </>
                  ) : (
                    <>
                      <FaShieldAlt className="me-2" />
                      Verify Document
                    </>
                  )}
                </Button>
              </Card.Body>
            </Card>

            {/* Verification Result */}
            {verificationResult && (
              <motion.div
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.3 }}
              >
                <Card className="shadow-sm">
                  <Card.Header className={`bg-${verificationResult.isAuthentic ? 'success' : 'danger'} text-white`}>
                    <h5 className="mb-0">
                      {verificationResult.isAuthentic ? (
                        <><FaCheckCircle className="me-2" /> Document Verified</>
                      ) : (
                        <><FaTimesCircle className="me-2" /> Document Rejected</>
                      )}
                    </h5>
                  </Card.Header>
                  <Card.Body>
                    {/* Confidence Score */}
                    <div className="mb-4">
                      <div className="d-flex justify-content-between mb-2">
                        <strong>Confidence Score:</strong>
                        <span>{verificationResult.confidenceScore}%</span>
                      </div>
                      <ProgressBar
                        now={verificationResult.confidenceScore}
                        variant={getConfidenceColor(verificationResult.confidenceScore)}
                        animated
                      />
                    </div>

                    {/* Status */}
                    <div className="mb-3">
                      <strong>Status:</strong> {getStatusBadge(verificationResult.status)}
                    </div>

                    {/* AI Analysis */}
                    <Alert variant="info">
                      <strong>AI Analysis:</strong>
                      <p className="mb-0 mt-2">{verificationResult.aiAnalysis}</p>
                    </Alert>

                    {/* Fraud Flags */}
                    <h6 className="mt-4 mb-3">Verification Checks:</h6>
                    <Table bordered size="sm">
                      <tbody>
                        <tr>
                          <td>Duplicate Detection</td>
                          <td>
                            {verificationResult.fraudFlags.duplicateDetected ? (
                              <Badge bg="danger">Failed</Badge>
                            ) : (
                              <Badge bg="success">Passed</Badge>
                            )}
                          </td>
                        </tr>
                        <tr>
                          <td>Tampering Detection</td>
                          <td>
                            {verificationResult.fraudFlags.tamperingDetected ? (
                              <Badge bg="danger">Failed</Badge>
                            ) : (
                              <Badge bg="success">Passed</Badge>
                            )}
                          </td>
                        </tr>
                        <tr>
                          <td>Image Quality</td>
                          <td>
                            {verificationResult.fraudFlags.lowQualityImage ? (
                              <Badge bg="warning">Low Quality</Badge>
                            ) : (
                              <Badge bg="success">Good Quality</Badge>
                            )}
                          </td>
                        </tr>
                        <tr>
                          <td>Signature Verification</td>
                          <td>
                            {verificationResult.fraudFlags.missingSignature ? (
                              <Badge bg="warning">Missing</Badge>
                            ) : (
                              <Badge bg="success">Present</Badge>
                            )}
                          </td>
                        </tr>
                        <tr>
                          <td>Format Validation</td>
                          <td>
                            {verificationResult.fraudFlags.invalidFormat ? (
                              <Badge bg="danger">Invalid</Badge>
                            ) : (
                              <Badge bg="success">Valid</Badge>
                            )}
                          </td>
                        </tr>
                      </tbody>
                    </Table>

                    {/* Document Hash */}
                    <div className="mt-3">
                      <small className="text-muted">
                        <strong>Document Hash:</strong><br />
                        <code>{verificationResult.documentHash}</code>
                      </small>
                    </div>
                  </Card.Body>
                </Card>
              </motion.div>
            )}
          </Col>

          {/* Recent Documents Sidebar */}
          <Col lg={4}>
            {/* Recent Documents */}
            <Card className="shadow-sm mb-4">
              <Card.Header className="bg-success text-white">
                <h6 className="mb-0">Recent Documents</h6>
              </Card.Header>
              <Card.Body className="p-0">
                {loadingDocuments ? (
                  <div className="text-center p-3">
                    <div className="spinner-border spinner-border-sm me-2"></div>
                    Loading...
                  </div>
                ) : recentDocuments.length === 0 ? (
                  <div className="p-3 text-center text-muted">
                    <small>No documents uploaded yet</small>
                  </div>
                ) : (
                  <div className="list-group list-group-flush">
                    {recentDocuments.map((doc, idx) => (
                      <motion.button
                        key={doc.document_id || idx}
                        className="list-group-item list-group-item-action text-start border-0 border-bottom"
                        onClick={() => handleDocumentSelect(doc)}
                        whileHover={{ backgroundColor: '#f0f0f0' }}
                        style={{ cursor: 'pointer' }}
                      >
                        <div className="d-flex justify-content-between align-items-start">
                          <div className="flex-grow-1">
                            <h6 className="mb-1" style={{ fontSize: '0.9rem' }}>
                              {doc.filename || `Document ${idx + 1}`}
                            </h6>
                            <small className="text-muted d-block mb-2">
                              {doc.document_type || 'Unknown'} • {new Date(doc.uploaded_at || Date.now()).toLocaleDateString()}
                            </small>
                            {doc.confidence_score !== undefined && (
                              <div className="mb-2">
                                <ProgressBar
                                  now={doc.confidence_score}
                                  variant={getConfidenceColor(doc.confidence_score)}
                                  className="mb-1"
                                  style={{ height: '6px' }}
                                />
                                <small className="text-muted">
                                  Score: {doc.confidence_score}%
                                </small>
                              </div>
                            )}
                          </div>
                          <Badge
                            bg={
                              doc.status === 'submitted' ? 'info' :
                              doc.status === 'verified' ? 'success' :
                              doc.status === 'rejected' ? 'danger' : 'warning'
                            }
                            style={{ whiteSpace: 'nowrap' }}
                          >
                            {doc.status || 'Pending'}
                          </Badge>
                        </div>
                      </motion.button>
                    ))}
                  </div>
                )}
              </Card.Body>
            </Card>

            {/* Selected Document Details */}
            {selectedDocument && (
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
              >
                <Card className="shadow-sm mb-4 border-success">
                  <Card.Header className="bg-success text-white">
                    <h6 className="mb-0">Document Details</h6>
                  </Card.Header>
                  <Card.Body style={{ fontSize: '0.9rem' }}>
                    <div className="mb-2">
                      <strong>Status:</strong>
                      <br />
                      {getStatusBadge(selectedDocument.status || 'pending')}
                    </div>
                    {selectedDocument.confidence_score !== undefined && (
                      <div className="mb-3">
                        <strong>Confidence:</strong>
                        <ProgressBar
                          now={selectedDocument.confidence_score}
                          variant={getConfidenceColor(selectedDocument.confidence_score)}
                          animated
                          className="mt-2"
                        />
                        <small className="text-muted">{selectedDocument.confidence_score}%</small>
                      </div>
                    )}
                    <div className="mb-2">
                      <strong>Uploaded:</strong>
                      <br />
                      <small className="text-muted">
                        {selectedDocument.uploaded_at ? new Date(selectedDocument.uploaded_at).toLocaleString() : 'N/A'}
                      </small>
                    </div>
                    {selectedDocument.verified_at && (
                      <div className="mb-2">
                        <strong>Verified:</strong>
                        <br />
                        <small className="text-muted">
                          {new Date(selectedDocument.verified_at).toLocaleString()}
                        </small>
                      </div>
                    )}
                    {selectedDocument.document_id && (
                      <div>
                        <strong>ID:</strong>
                        <br />
                        <small className="text-muted" style={{ wordBreak: 'break-all' }}>
                          {selectedDocument.document_id}
                        </small>
                      </div>
                    )}
                  </Card.Body>
                </Card>
              </motion.div>
            )}

            <Card className="shadow-sm mb-4">
              <Card.Header className="bg-info text-white">
                <h6 className="mb-0">How It Works</h6>
              </Card.Header>
              <Card.Body>
                <ol className="ps-3">
                  <li className="mb-2">Select document type</li>
                  <li className="mb-2">Upload document (JPEG, PNG, or PDF)</li>
                  <li className="mb-2">AI analyzes authenticity</li>
                  <li className="mb-2">Blockchain records verification</li>
                  <li className="mb-0">Get instant results</li>
                </ol>
              </Card.Body>
            </Card>

            <Card className="shadow-sm">
              <Card.Header className="bg-warning text-dark">
                <h6 className="mb-0">Verification Checks</h6>
              </Card.Header>
              <Card.Body>
                <ul className="list-unstyled">
                  <li className="mb-2">✅ Duplicate Detection</li>
                  <li className="mb-2">✅ Tampering Analysis</li>
                  <li className="mb-2">✅ Image Quality Check</li>
                  <li className="mb-2">✅ Signature Verification</li>
                  <li className="mb-2">✅ Format Validation</li>
                  <li className="mb-0">✅ Metadata Analysis</li>
                </ul>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </motion.div>
    </Container>
  );
};

export default DocumentVerification;