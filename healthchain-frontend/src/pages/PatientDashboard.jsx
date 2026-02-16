import { useState, useEffect } from "react";
import { Container, Button, Toast, ToastContainer, Form, Card, Alert, Badge } from "react-bootstrap";
import { useAuth } from "../contexts/AuthContext";
import { useRabby } from "../contexts/Web3ModalContext";
import { useContracts } from "../contexts/ContractsContext";
import WalletConnection from "../components/WalletConnection";
import { FiActivity, FiZap, FiMoon, FiStar, FiPlus } from "react-icons/fi";
import { FaUpload, FaFileAlt } from "react-icons/fa";
import * as blockchainService from "../services/blockchainService";
import "./PatientDashboard.css";

const PatientDashboard = () => {
  const { user } = useAuth();
  const { isConnected, account, getUserId } = useRabby();
  const { getWellnessPoints, getActiveDiscounts, getClaims, awardWellnessPoints, redeemDiscount, submitClaim, WELLNESS_THRESHOLDS } = useContracts();
  
  const [wellnessData, setWellnessData] = useState(null);
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [showPolicyForm, setShowPolicyForm] = useState(false);
  const [policyForm, setPolicyForm] = useState({
    coverage: "100000",
    applyDiscount: false
  });
  const [discountRedeemed, setDiscountRedeemed] = useState(false);
  const [policies, setPolicies] = useState([]);
  const [showClaimForm, setShowClaimForm] = useState(false);
  const [claimForm, setClaimForm] = useState({
    policyId: "",
    amount: "",
    claimType: "medical",
    description: ""
  });
  const [healthData] = useState(() => ({
    steps: Math.floor(Math.random() * (20000 - 5000 + 1)) + 5000, // 5,000-20,000
    workouts: Math.floor(Math.random() * 7) + 1, // 1-7
    sleepHours: Math.floor(Math.random() * (9 - 5 + 1)) + 5, // 5-9 hours
  }));

  // Document Upload for Claims
  const [claimDocument, setClaimDocument] = useState(null);
  const [documentError, setDocumentError] = useState(null);
  const [dragActive, setDragActive] = useState(false);
  const [uploadingDocument, setUploadingDocument] = useState(false);
  const [expandedClaimId, setExpandedClaimId] = useState(null);

  // Calculate premium based on coverage amount
  const calculatePremium = (coverage, hasDiscount = false) => {
    const coverageNum = parseFloat(coverage);
    if (isNaN(coverageNum) || coverageNum <= 0) {
      return 0;
    }
    
    const riskFactor = 0.05; // 5% annual risk factor
    let monthlyPremium = (coverageNum * riskFactor) / 12;
    
    // Apply 5% discount if user has redeemed wellness points
    if (hasDiscount) {
      monthlyPremium = monthlyPremium * 0.95; // 5% discount
    }
    
    return Math.round(monthlyPremium);
  };

  // Calculate remaining coverage for a policy
  const calculateRemainingCoverage = (policy) => {
    // Use backend-provided remaining_coverage if available, otherwise calculate
    if (policy.remaining_coverage !== undefined) {
      return parseFloat(policy.remaining_coverage);
    }
    const totalCoverage = parseFloat(policy.coverage_amount);
    const claimedAmount = policy.claimed_amount ? parseFloat(policy.claimed_amount) : 0;
    return Math.max(0, totalCoverage - claimedAmount);
  };

  // Get active policies for claim submission
  const getActivePolicies = () => {
    return policies.filter(p => p.status === 'ACTIVE');
  };

  // Document Upload Helpers for Claims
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
      validateAndSetDocument(e.dataTransfer.files[0]);
    }
  };

  const validateAndSetDocument = (file) => {
    const maxSize = 10 * 1024 * 1024; // 10MB
    const allowedTypes = ['image/jpeg', 'image/png', 'image/jpg', 'application/pdf'];

    if (!allowedTypes.includes(file.type)) {
      setDocumentError('Invalid file type. Please upload JPEG, PNG, or PDF files only.');
      return;
    }

    if (file.size > maxSize) {
      setDocumentError('File size exceeds 10MB limit.');
      return;
    }

    setClaimDocument(file);
    setDocumentError(null);
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) {
      validateAndSetDocument(file);
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      if (!isConnected || !account) return;
      try {
        const fitnessUserId = getUserId(account);
        
        // Get wellness points from backend smart contract
        const points = await getWellnessPoints(fitnessUserId);
        const discounts = await getActiveDiscounts(fitnessUserId);
        const claims = await getClaims(fitnessUserId);
        
        // Fetch policies
        const policiesResponse = await blockchainService.getPoliciesByHolder(account);
        setPolicies(policiesResponse.policies || []);

        setWellnessData({
          points: points?.success ? points.points : { currentBalance: 0, totalEarned: 0 },
          discounts: discounts || [],
          claims: claims?.success ? claims.claims : [],
        });
      } catch (error) {
        console.error("Error fetching wellness data:", error);
      }
    };
    fetchData();
  }, [isConnected, account, getWellnessPoints, getActiveDiscounts, getClaims, getUserId]);

  const handleAwardPoints = async () => {
    if (!isConnected || !account) {
      setToastMessage("Please connect your wallet first");
      setShowToast(true);
      return;
    }
    try {
      setLoading(true);
      const fitnessUserId = getUserId(account);
      
      console.log('Awarding points for user:', fitnessUserId);
      console.log('Fitness data:', healthData);
      
      const result = await awardWellnessPoints(fitnessUserId, {
        dailySteps: healthData.steps,
        weeklyWorkouts: healthData.workouts,
        sleepHours: Math.floor(healthData.sleepHours),
      });
      
      console.log('Award points result:', result);
      
      // Show success message with transaction details
      const txId = result.transaction_id ? result.transaction_id.substring(0, 8) + '...' : 'N/A';
      setToastMessage(`✓ Points awarded! Earned ${result.pointsAwarded || 0} points. TX: ${txId}`);
      setShowToast(true);
      
      // Wait a moment for backend to process
      await new Promise(resolve => setTimeout(resolve, 500));
      
      // Refresh wellness points from backend
      console.log('Fetching updated points...');
      const points = await getWellnessPoints(fitnessUserId);
      console.log('Updated points:', points);
      
      setWellnessData(prev => ({
        ...prev,
        points: points?.success ? points.points : prev.points,
      }));
    } catch (error) {
      console.error('Error in handleAwardPoints:', error);
      setToastMessage("Failed to award points: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  const handleRedeemDiscount = async () => {
    if (!isConnected || !account) {
      setToastMessage("Please connect your wallet first");
      setShowToast(true);
      return;
    }
    try {
      setLoading(true);
      const fitnessUserId = getUserId(account);
      const currentPoints = wellnessData?.points?.currentBalance || 0;
      if (currentPoints < WELLNESS_THRESHOLDS.PREMIUM_DISCOUNT_COST) {
        setToastMessage(`Not enough points! You need ${WELLNESS_THRESHOLDS.PREMIUM_DISCOUNT_COST} points but have ${currentPoints}.`);
        setShowToast(true);
        return;
      }
      
      console.log('Redeeming discount for user:', fitnessUserId);
      const result = await redeemDiscount(fitnessUserId);
      
      console.log('Redeem discount result:', result);
      setToastMessage("✓ Discount redeemed successfully! You can now apply it to your next policy.");
      setShowToast(true);
      
      // Mark discount as redeemed
      setDiscountRedeemed(true);
      
      // Wait a moment for backend to process
      await new Promise(resolve => setTimeout(resolve, 500));
      
      // Refresh wellness points from backend
      console.log('Fetching updated points after redemption...');
      const points = await getWellnessPoints(fitnessUserId);
      console.log('Updated points:', points);
      
      const discounts = await getActiveDiscounts(fitnessUserId);
      setWellnessData(prev => ({
        ...prev,
        points: points?.success ? points.points : prev.points,
        discounts: discounts || prev.discounts,
      }));
    } catch (error) {
      console.error('Error in handleRedeemDiscount:', error);
      setToastMessage("Failed to redeem discount: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitClaim = async (e) => {
    e.preventDefault();
    if (!isConnected || !account) {
      setToastMessage("Please connect your wallet first");
      setShowToast(true);
      return;
    }

    // Validate form
    if (!claimForm.policyId) {
      setToastMessage("Please select a policy");
      setShowToast(true);
      return;
    }

    if (!claimForm.amount || parseFloat(claimForm.amount) <= 0) {
      setToastMessage("Please enter a valid claim amount");
      setShowToast(true);
      return;
    }

    if (!claimForm.description.trim()) {
      setToastMessage("Please enter a claim description");
      setShowToast(true);
      return;
    }

    if (!claimDocument) {
      setToastMessage("Please upload a supporting document");
      setShowToast(true);
      return;
    }

    // Check if claim amount exceeds remaining coverage
    const selectedPolicy = policies.find(p => p.id === claimForm.policyId);
    if (!selectedPolicy) {
      setToastMessage("Selected policy not found");
      setShowToast(true);
      return;
    }

    const remainingCoverage = calculateRemainingCoverage(selectedPolicy);
    if (parseFloat(claimForm.amount) > remainingCoverage) {
      setToastMessage(`Claim amount exceeds remaining coverage of ₹${remainingCoverage.toLocaleString()}`);
      setShowToast(true);
      return;
    }

    try {
      setLoading(true);
      
      // First upload the document to document verification service
      setUploadingDocument(true);
      const formData = new FormData();
      formData.append('file', claimDocument);
      formData.append('claim_id', claimForm.policyId);
      formData.append('document_type', 'medical_bill');
      formData.append('patient_id', account);
      formData.append('patient_wallet', account);
      formData.append('consent_given', 'true');
      formData.append('sender', account);

      const DOC_SERVICE_URL = 'http://localhost:8001';
      const docResponse = await fetch(`${DOC_SERVICE_URL}/api/documents/document`, {
        method: 'POST',
        body: formData
      });

      if (!docResponse.ok) {
        const errorData = await docResponse.json();
        throw new Error(errorData.detail || 'Document upload failed');
      }

      const docData = await docResponse.json();
      setUploadingDocument(false);

      // Then submit the claim with document reference
      const result = await blockchainService.submitClaim(
        account,
        claimForm.policyId,
        claimForm.amount,
        claimForm.description,
        docData.document_id // Include document ID
      );
      
      setToastMessage(`✓ Claim submitted successfully! Claim ID: ${result.claim_id}`);
      setShowToast(true);
      
      // Reset form
      setClaimForm({
        policyId: "",
        amount: "",
        claimType: "medical",
        description: ""
      });
      setClaimDocument(null);
      setDocumentError(null);
      setShowClaimForm(false);
      
      // Refresh policies to update claimed amounts
      const policiesResponse = await blockchainService.getPoliciesByHolder(account);
      setPolicies(policiesResponse.policies || []);
    } catch (error) {
      setToastMessage("Failed to submit claim: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
      setUploadingDocument(false);
    }
  };

  const handleCreatePolicy = async (e) => {
    e.preventDefault();
    if (!isConnected || !account) {
      setToastMessage("Please connect your wallet first");
      setShowToast(true);
      return;
    }
    try {
      setLoading(true);
      const calculatedPremium = calculatePremium(policyForm.coverage, policyForm.applyDiscount);
      
      const result = await blockchainService.createPolicy(
        account,
        account, // Use wallet address as holder ID
        policyForm.coverage,
        calculatedPremium,
        policyForm.applyDiscount // Pass discount flag to backend
      );
      
      const discountText = policyForm.applyDiscount ? " with 5% premium discount" : "";
      setToastMessage(`✓ Policy created: ${result.policy_id}${discountText}`);
      setShowToast(true);
      setShowPolicyForm(false);
      setPolicyForm({ coverage: "100000", applyDiscount: false });
      setDiscountRedeemed(false); // Reset discount flag after policy creation
      
      // Refresh policies and points
      const policiesResponse = await blockchainService.getPoliciesByHolder(account);
      setPolicies(policiesResponse.policies || []);
      
      // Refresh wellness points
      const fitnessUserId = getUserId(account);
      const points = await getWellnessPoints(fitnessUserId);
      setWellnessData(prev => ({
        ...prev,
        points: points?.success ? points.points : prev.points,
      }));
    } catch (error) {
      setToastMessage("Failed to create policy: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  const handleDeletePolicy = async (policyId) => {
    if (!window.confirm('Are you sure you want to delete this policy?')) {
      return;
    }
    try {
      setLoading(true);
      await blockchainService.deletePolicy(policyId);
      setToastMessage("✓ Policy deleted successfully!");
      setShowToast(true);
      
      // Refresh policies
      const policiesResponse = await blockchainService.getPoliciesByHolder(account);
      setPolicies(policiesResponse.policies || []);
    } catch (error) {
      setToastMessage("Failed to delete policy: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="dashboard-container">
      <Container className="dashboard-content">
        {/* Header */}
        <div className="dashboard-header">
          <div className="header-left">
            <h1 className="dashboard-title">Welcome back, {user?.name}!</h1>
            <p className="dashboard-subtitle">Your health & wellness overview</p>
          </div>
          <WalletConnection />
        </div>

        {/* Policy Section */}
        <div className="policy-header-section">
          <h3>Insurance Policies</h3>
          <Button 
            size="sm"
            variant="primary"
            onClick={() => setShowPolicyForm(!showPolicyForm)}
          >
            {showPolicyForm ? "Cancel" : "+ Create New Policy"}
          </Button>
        </div>

        {showPolicyForm && (
          <div className="policy-form-card">
            <h3>Create Insurance Policy</h3>
            <Form onSubmit={handleCreatePolicy}>
              <Form.Group className="mb-3">
                <Form.Label>Coverage Amount (₹)</Form.Label>
                <Form.Control
                  type="number"
                  value={policyForm.coverage}
                  onChange={(e) => setPolicyForm({ ...policyForm, coverage: e.target.value })}
                  required
                />
              </Form.Group>
              <Form.Group className="mb-3">
                <Form.Label>Monthly Premium (₹)</Form.Label>
                <Form.Control
                  type="text"
                  value={calculatePremium(policyForm.coverage, policyForm.applyDiscount).toString()}
                  disabled
                  readOnly
                />
                <Form.Text className="text-muted">
                  Auto-calculated: (Coverage × 5% risk factor) ÷ 12 months
                </Form.Text>
              </Form.Group>

              {/* Premium Discount Option */}
              <Card className="mb-3 border-info">
                <Card.Header className="bg-info text-white">
                  <h6 className="mb-0">💰 Premium Discount</h6>
                </Card.Header>
                <Card.Body>
                  <div className="mb-3">
                    <p className="text-muted mb-2">
                      Redeem 100 wellness points for 5% discount on this policy premium
                    </p>
                    <div className="d-flex justify-content-between align-items-center mb-3">
                      <span>Available Points to Redeem:</span>
                      <strong className="text-primary">{wellnessData?.points?.currentBalance || 0} / {WELLNESS_THRESHOLDS.PREMIUM_DISCOUNT_COST}</strong>
                    </div>
                  </div>

                  {!discountRedeemed ? (
                    <Alert variant="warning" className="mb-0">
                      🔒 Redeem points first to unlock discount
                    </Alert>
                  ) : (
                    <Form.Check
                      type="checkbox"
                      label="✓ Apply 5% Premium Discount"
                      checked={policyForm.applyDiscount}
                      onChange={(e) => setPolicyForm({ ...policyForm, applyDiscount: e.target.checked })}
                    />
                  )}

                  {policyForm.applyDiscount && discountRedeemed && (
                    <Alert variant="success" className="mt-3 mb-0">
                      ✓ 5% discount applied! New premium: ₹{calculatePremium(policyForm.coverage, true)}
                    </Alert>
                  )}
                </Card.Body>
              </Card>

              <Button 
                variant="primary" 
                type="submit" 
                disabled={loading || !isConnected}
              >
                {loading ? "Creating..." : "Create Policy"}
              </Button>
            </Form>
          </div>
        )}

        {policies.length > 0 && (
          <div className="policies-section">
            <h3>Your Policies ({policies.length})</h3>
            <div className="policies-list">
              {policies.map((policy) => (
                <div key={policy.id} className="policy-item">
                  <div className="policy-info">
                    <strong>{policy.id}</strong>
                    <span className={`badge ${policy.status === 'ACTIVE' ? 'bg-success' : 'bg-secondary'}`}>
                      {policy.status}
                    </span>
                    {policy.has_discount && (
                      <span className="badge bg-info ms-2">
                        ✓ 5% Discount Applied
                      </span>
                    )}
                  </div>
                  <div className="policy-details">
                    <span>Coverage: ₹{policy.coverage_amount.toLocaleString()}</span>
                    <span>Remaining: ₹{calculateRemainingCoverage(policy).toLocaleString()}</span>
                    <span>Premium: ₹{policy.premium}/month</span>
                  </div>
                  <button 
                    className="policy-delete-btn"
                    onClick={() => handleDeletePolicy(policy.id)}
                    disabled={loading}
                    title="Delete this policy"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Stats Grid - 4 columns */}
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon icon-steps">
              <FiActivity size={28} />
            </div>
            <div className="stat-content">
              <p className="stat-label">Steps Today</p>
              <p className="stat-value">{healthData.steps.toLocaleString()}</p>
              <span className="stat-badge">
                {healthData.steps >= 10000 ? "Goal Reached!" : "Keep Going!"}
              </span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon icon-workouts">
              <FiZap size={28} />
            </div>
            <div className="stat-content">
              <p className="stat-label">Weekly Workouts</p>
              <p className="stat-value">{healthData.workouts}</p>
              <span className="stat-badge">
                {healthData.workouts >= 3 ? "Active" : "Low Activity"}
              </span>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon icon-sleep">
              <FiMoon size={28} />
            </div>
            <div className="stat-content">
              <p className="stat-label">Sleep Last Night</p>
              <p className="stat-value">{healthData.sleepHours}h</p>
              <span className="stat-badge">
                {healthData.sleepHours >= 9 ? "Healthy" : "Needs Rest"}
              </span>
            </div>
          </div>

          <div className="stat-card points-card">
            <div className="stat-icon icon-points">
              <FiStar size={28} />
            </div>
            <div className="stat-content">
              <p className="stat-label">Wellness Points</p>
              <p className="stat-value">{wellnessData?.points?.currentBalance || 0}</p>
              <p className="stat-small">Earned: {wellnessData?.points?.totalEarned || 0}</p>
            </div>
          </div>
        </div>



        {/* Action Cards Grid - 2 columns */}
        <div className="action-grid">
          <div className="action-card">
            <h3 className="action-title">
              <FiPlus size={20} />
              Earn Points
            </h3>
            <p className="action-desc">Award points based on your fitness activity</p>
            <Button 
              className="action-btn primary-btn"
              onClick={handleAwardPoints}
              disabled={loading || !isConnected}
            >
              {loading ? "Processing..." : "Award Points"}
            </Button>
          </div>

          <div className="action-card">
            <h3 className="action-title">
              <FiStar size={20} />
              Premium Discount
            </h3>
            <p className="action-desc">Use {WELLNESS_THRESHOLDS.PREMIUM_DISCOUNT_COST} points for 5% discount on next policy premium</p>
            <Button 
              className="action-btn success-btn"
              onClick={handleRedeemDiscount}
              disabled={loading || !isConnected || (wellnessData?.points?.currentBalance || 0) < WELLNESS_THRESHOLDS.PREMIUM_DISCOUNT_COST}
            >
              {loading ? "Processing..." : "Redeem Now"}
            </Button>
          </div>
        </div>

        {/* Claim Form Section */}
        <div className="claim-header-section">
          <h3>Submit Insurance Claim</h3>
          <Button 
            size="sm"
            variant="primary"
            onClick={() => setShowClaimForm(!showClaimForm)}
          >
            {showClaimForm ? "Cancel" : "+ New Claim"}
          </Button>
        </div>

        {showClaimForm && getActivePolicies().length > 0 && (
          <div className="claim-form-card">
            <h3>Submit Claim</h3>
            <Form onSubmit={handleSubmitClaim}>
              <Form.Group className="mb-3">
                <Form.Label>Select Policy</Form.Label>
                <Form.Select
                  value={claimForm.policyId}
                  onChange={(e) => setClaimForm({ ...claimForm, policyId: e.target.value })}
                  required
                >
                  <option value="">-- Select a policy --</option>
                  {getActivePolicies().map((policy) => (
                    <option key={policy.id} value={policy.id}>
                      {policy.id} - Coverage: ₹{policy.coverage_amount.toLocaleString()} | Remaining: ₹{calculateRemainingCoverage(policy).toLocaleString()}
                    </option>
                  ))}
                </Form.Select>
              </Form.Group>

              <Form.Group className="mb-3">
                <Form.Label>Claim Type</Form.Label>
                <Form.Select
                  value={claimForm.claimType}
                  onChange={(e) => setClaimForm({ ...claimForm, claimType: e.target.value })}
                >
                  <option value="medical">Medical</option>
                  <option value="hospitalization">Hospitalization</option>
                  <option value="surgery">Surgery</option>
                  <option value="emergency">Emergency</option>
                  <option value="other">Other</option>
                </Form.Select>
              </Form.Group>

              <Form.Group className="mb-3">
                <Form.Label>Claim Amount (₹)</Form.Label>
                <Form.Control
                  type="number"
                  placeholder="Enter claim amount"
                  value={claimForm.amount}
                  onChange={(e) => setClaimForm({ ...claimForm, amount: e.target.value })}
                  required
                />
                {claimForm.policyId && (
                  <Form.Text className="text-muted">
                    Max available: ₹{calculateRemainingCoverage(policies.find(p => p.id === claimForm.policyId) || {}).toLocaleString()}
                  </Form.Text>
                )}
              </Form.Group>

              <Form.Group className="mb-3">
                <Form.Label>Description</Form.Label>
                <Form.Control
                  as="textarea"
                  rows={3}
                  placeholder="Describe your claim..."
                  value={claimForm.description}
                  onChange={(e) => setClaimForm({ ...claimForm, description: e.target.value })}
                  required
                />
              </Form.Group>

              {/* Document Upload Section */}
              <Card className="mb-3 border-info">
                <Card.Header className="bg-info text-white">
                  <h6 className="mb-0">
                    <FaUpload className="me-2" />
                    Supporting Document (Required)
                  </h6>
                </Card.Header>
                <Card.Body>
                  <p className="text-muted small mb-3">
                    Upload medical documents to support your claim (JPEG, PNG, or PDF - Max 10MB)
                  </p>

                  {/* Drag & Drop Zone */}
                  <div
                    className={`border-3 border-dashed rounded p-4 text-center mb-3 ${
                      dragActive ? 'border-primary bg-light' : 'border-secondary'
                    }`}
                    onDragEnter={handleDrag}
                    onDragLeave={handleDrag}
                    onDragOver={handleDrag}
                    onDrop={handleDrop}
                    style={{ cursor: 'pointer' }}
                  >
                    <FaFileAlt size={40} className="text-muted mb-2" />
                    <h6>Drag & Drop Document Here</h6>
                    <p className="text-muted mb-2">or</p>
                    <Form.Control
                      type="file"
                      accept="image/jpeg,image/png,image/jpg,application/pdf"
                      onChange={handleFileSelect}
                      style={{ display: 'none' }}
                      id="claimFileInput"
                    />
                    <Button
                      variant="outline-primary"
                      size="sm"
                      onClick={() => document.getElementById('claimFileInput').click()}
                    >
                      Browse Files
                    </Button>
                  </div>

                  {/* Selected File Info */}
                  {claimDocument && (
                    <Alert variant="success" className="mb-3">
                      <strong>✓ File Selected:</strong> {claimDocument.name} ({(claimDocument.size / 1024).toFixed(2)} KB)
                    </Alert>
                  )}

                  {/* Error Message */}
                  {documentError && (
                    <Alert variant="danger" dismissible onClose={() => setDocumentError(null)}>
                      {documentError}
                    </Alert>
                  )}
                </Card.Body>
              </Card>

              <Button 
                variant="primary" 
                type="submit" 
                disabled={loading || !isConnected || getActivePolicies().length === 0 || uploadingDocument}
              >
                {loading || uploadingDocument ? "Submitting..." : "Submit Claim"}
              </Button>
            </Form>
          </div>
        )}

        {showClaimForm && getActivePolicies().length === 0 && (
          <div className="alert-box">
            <p>No active policies available. Please create a policy first.</p>
          </div>
        )}

        {/* Info Sections Grid - 2 columns */}
        <div className="info-grid">
          <div className="info-section">
            <h3 className="section-title">Recent Claims</h3>
            <div className="info-list">
              {wellnessData?.claims && wellnessData.claims.length > 0 ? (
                wellnessData.claims.map((claim) => (
                  <div key={claim.id} className="info-item-expandable">
                    <div className="info-item">
                      <span className="info-label">{claim.description || "Claim"}</span>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <span className="info-value">₹{claim.amount}</span>
                        <button 
                          className="btn-view-claim"
                          onClick={() => setExpandedClaimId(expandedClaimId === claim.id ? null : claim.id)}
                          style={{
                            padding: '4px 12px',
                            fontSize: '12px',
                            background: '#4CAF50',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer'
                          }}
                        >
                          {expandedClaimId === claim.id ? 'Hide' : 'View'}
                        </button>
                      </div>
                    </div>
                    {expandedClaimId === claim.id && (
                      <div className="claim-details" style={{
                        marginTop: '10px',
                        padding: '15px',
                        background: '#f8f9fa',
                        borderRadius: '8px',
                        fontSize: '14px'
                      }}>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Claim ID:</strong> {claim.id}
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Policy ID:</strong> {claim.policy_id}
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Amount:</strong> ₹{claim.amount}
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Status:</strong> <span style={{
                            padding: '2px 8px',
                            borderRadius: '4px',
                            background: claim.status === 'APPROVED' ? '#d4edda' : 
                                       claim.status === 'REJECTED' ? '#f8d7da' : '#fff3cd',
                            color: claim.status === 'APPROVED' ? '#155724' : 
                                   claim.status === 'REJECTED' ? '#721c24' : '#856404'
                          }}>{claim.status}</span>
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Description:</strong> {claim.description}
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Fraud Risk Score:</strong> {(claim.fraud_risk_score * 100).toFixed(1)}%
                        </div>
                        <div style={{ marginBottom: '8px' }}>
                          <strong>Submitted:</strong> {new Date(claim.created_at).toLocaleString()}
                        </div>
                        {claim.paid_at && (
                          <div style={{ marginBottom: '8px' }}>
                            <strong>Paid:</strong> {new Date(claim.paid_at).toLocaleString()}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <p className="info-empty">No claims yet</p>
              )}
            </div>
          </div>

        </div>
      </Container>

      {/* Toast */}
      <ToastContainer position="bottom-end" className="p-3">
        <Toast show={showToast} onClose={() => setShowToast(false)} delay={3000} autohide>
          <Toast.Body className={toastMessage.includes("✓") ? "bg-success text-white" : "bg-danger text-white"}>
            {toastMessage}
          </Toast.Body>
        </Toast>
      </ToastContainer>
    </div>
  );
};

export default PatientDashboard;
