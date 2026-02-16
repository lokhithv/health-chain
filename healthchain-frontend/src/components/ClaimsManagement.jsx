import { useState, useEffect } from 'react';
import { useBlockchain } from '../contexts/BlockchainContext';
import {
  submitClaim,
  getAllClaims,
  approveClaim,
  rejectClaim,
  payClaim,
  deleteClaim
} from '../services/blockchainService';

export default function ClaimsManagement() {
  const { userAddress } = useBlockchain();
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState(null);

  // Form state
  const [formData, setFormData] = useState({
    policyID: '',
    amount: '',
    description: ''
  });

  // Document upload state
  const [uploadFile, setUploadFile] = useState(null);
  const [uploadingDocument, setUploadingDocument] = useState(false);
  const [uploadMessage, setUploadMessage] = useState(null);

  // Fetch claims on mount
  useEffect(() => {
    fetchClaims();
  }, []);

  const fetchClaims = async () => {
    try {
      setLoading(true);
      const result = await getAllClaims();
      setClaims(result.claims || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitClaim = async (e) => {
    e.preventDefault();

    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const result = await submitClaim(
        userAddress,
        formData.policyID,
        formData.amount,
        formData.description
      );

      setMessage(
        `Claim submitted: ${result.claim_id} (Fraud Risk: ${(result.fraud_risk_score * 100).toFixed(1)}%)`
      );
      setFormData({ policyID: '', amount: '', description: '' });

      // Refresh claims
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveClaim = async (claimId) => {
    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      await approveClaim(userAddress, claimId);
      setMessage(`Claim ${claimId} approved`);
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRejectClaim = async (claimId) => {
    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      await rejectClaim(userAddress, claimId);
      setMessage(`Claim ${claimId} rejected`);
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handlePayClaim = async (claimId) => {
    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setLoading(true);
      await payClaim(userAddress, claimId);
      setMessage(`Claim ${claimId} paid`);
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteClaim = async (claimId) => {
    if (!window.confirm('Are you sure you want to delete this claim? This action cannot be undone.')) {
      return;
    }

    try {
      setLoading(true);
      await deleteClaim(claimId);
      setMessage(`Claim ${claimId} deleted successfully`);
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUploadDocument = async (claimId) => {
    if (!uploadFile) {
      setError('Please select a file to upload');
      return;
    }

    if (!userAddress) {
      setError('Please set your address first');
      return;
    }

    try {
      setUploadingDocument(true);
      setError(null);
      setUploadMessage(null);

      // Validate file type
      const allowedTypes = ['application/pdf', 'image/jpeg', 'image/png'];
      if (!allowedTypes.includes(uploadFile.type)) {
        setError('Invalid file type. Allowed: PDF, JPG, PNG');
        setUploadingDocument(false);
        return;
      }

      // Validate file size (5 MB max)
      const maxSize = 5 * 1024 * 1024;
      if (uploadFile.size > maxSize) {
        setError('File size exceeds 5 MB limit');
        setUploadingDocument(false);
        return;
      }

      // Create form data for document verification service
      const formDataUpload = new FormData();
      formDataUpload.append('file', uploadFile);
      formDataUpload.append('claim_id', claimId);
      formDataUpload.append('document_type', 'medical_bill');
      formDataUpload.append('patient_id', userAddress);
      formDataUpload.append('patient_wallet', userAddress);
      formDataUpload.append('consent_given', 'true');
      formDataUpload.append('sender', userAddress);

      // Upload document to document verification service
      const DOC_SERVICE_URL = 'http://localhost:8001';
      const response = await fetch(`${DOC_SERVICE_URL}/api/documents/document`, {
        method: 'POST',
        body: formDataUpload,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Upload failed');
      }

      const result = await response.json();
      setUploadMessage(
        `Document uploaded successfully: ${result.document_id}`
      );
      setUploadFile(null);

      // Refresh claims
      await fetchClaims();
    } catch (err) {
      setError(err.message);
    } finally {
      setUploadingDocument(false);
    }
  };

  const getFraudRiskColor = (score) => {
    if (score < 0.3) return 'low';
    if (score < 0.7) return 'medium';
    return 'high';
  };

  return (
    <div className="claims-management">
      <h2>Claims Management</h2>

      {/* Messages */}
      {error && <div className="error-message">{error}</div>}
      {message && <div className="success-message">{message}</div>}
      {uploadMessage && <div className="success-message">{uploadMessage}</div>}

      {/* Submit Claim Form */}
      <form onSubmit={handleSubmitClaim} className="claim-form">
        <h3>Submit New Claim</h3>

        <input
          type="text"
          placeholder="Policy ID"
          value={formData.policyID}
          onChange={(e) =>
            setFormData({ ...formData, policyID: e.target.value })
          }
          required
        />

        <input
          type="number"
          placeholder="Claim Amount"
          value={formData.amount}
          onChange={(e) =>
            setFormData({ ...formData, amount: e.target.value })
          }
          required
        />

        <textarea
          placeholder="Claim Description"
          value={formData.description}
          onChange={(e) =>
            setFormData({ ...formData, description: e.target.value })
          }
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? 'Submitting...' : 'Submit Claim'}
        </button>
      </form>

      {/* Claims List */}
      <div className="claims-list">
        <h3>Claims ({claims.length})</h3>

        {loading && <p>Loading...</p>}

        {claims.length === 0 && !loading && <p>No claims found</p>}

        {claims.map((claim) => (
          <div key={claim.id} className="claim-card">
            <div className="claim-header">
              <h4>{claim.id}</h4>
              <span className={`status ${claim.status.toLowerCase()}`}>
                {claim.status}
              </span>
              <span
                className={`fraud-risk ${getFraudRiskColor(claim.fraud_risk_score)}`}
              >
                Risk: {(claim.fraud_risk_score * 100).toFixed(1)}%
              </span>
            </div>

            <div className="claim-details">
              <p>
                <strong>Policy:</strong> {claim.policy_id}
              </p>
              <p>
                <strong>Amount:</strong> ${claim.amount}
              </p>
              <p>
                <strong>Description:</strong> {claim.description}
              </p>
              <p>
                <strong>Submitted:</strong>{' '}
                {new Date(claim.created_at).toLocaleDateString()}
              </p>
              {claim.document_verification_status && (
                <p>
                  <strong>Document Status:</strong>{' '}
                  <span className={`doc-status ${claim.document_verification_status.toLowerCase()}`}>
                    {claim.document_verification_status}
                  </span>
                </p>
              )}
              {claim.rejection_reason && (
                <p className="rejection-reason">
                  <strong>Rejection Reason:</strong> {claim.rejection_reason}
                </p>
              )}
            </div>

            <div className="claim-actions">
              {claim.status === 'PENDING' && (
                <>
                  <button
                    onClick={() => handleApproveClaim(claim.id)}
                    className="btn-approve"
                  >
                    Approve
                  </button>
                  <button
                    onClick={() => handleRejectClaim(claim.id)}
                    className="btn-reject"
                  >
                    Reject
                  </button>
                  <button
                    onClick={() => handleDeleteClaim(claim.id)}
                    className="btn-delete"
                  >
                    Delete
                  </button>
                </>
              )}

              {claim.status === 'APPROVED' && (
                <button
                  onClick={() => handlePayClaim(claim.id)}
                  className="btn-pay"
                >
                  Pay
                </button>
              )}

              {/* Document Upload Section */}
              <div className="document-upload-section">
                <h5>Upload Supporting Document</h5>
                <input
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                  disabled={uploadingDocument}
                />
                {uploadFile && (
                  <p className="file-info">
                    Selected: {uploadFile.name} ({(uploadFile.size / 1024).toFixed(2)} KB)
                  </p>
                )}
                <button
                  onClick={() => handleUploadDocument(claim.id)}
                  disabled={!uploadFile || uploadingDocument}
                  className="btn-upload"
                >
                  {uploadingDocument ? 'Uploading...' : 'Upload Document'}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
