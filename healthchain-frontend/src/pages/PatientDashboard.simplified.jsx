import React, { useState, useEffect } from "react";
import { Container, Row, Col, Card, Button, Badge, Alert, Toast, ToastContainer } from "react-bootstrap";
import { motion } from "framer-motion";
import { FaWalking, FaTrophy, FaFileInvoiceDollar, FaWallet, FaPlus, FaGift, FaShieldAlt, FaCheck } from "react-icons/fa";
import { useAuth } from "../contexts/AuthContext";
import { useRabby } from "../contexts/Web3ModalContext";
import { useContracts } from "../contexts/ContractsContext";
import WalletConnection from "../components/WalletConnection";

const PatientDashboard = () => {
  const { user } = useAuth();
  const { isConnected, account, getUserId } = useRabby();
  const { getWellnessPoints, getActiveDiscounts, getClaims, awardWellnessPoints, redeemDiscount, submitClaim } = useContracts();
  
  const [wellnessData, setWellnessData] = useState(null);
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [healthData] = useState({
    steps: 11403,
    workouts: 3,
    sleepHours: 7.5,
  });

  // Fetch wellness data
  useEffect(() => {
    const fetchData = async () => {
      if (!isConnected || !account) return;
      
      try {
        const fitnessUserId = getUserId(account);
        const points = await getWellnessPoints(fitnessUserId);
        const discounts = await getActiveDiscounts(fitnessUserId);
        const claims = await getClaims(fitnessUserId);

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
      const result = await awardWellnessPoints(fitnessUserId, {
        dailySteps: healthData.steps,
        weeklyWorkouts: healthData.workouts,
        sleepHours: Math.floor(healthData.sleepHours),
      });

      setToastMessage(`✓ Wellness points awarded! You earned ${result.pointsAwarded || "some"} points.`);
      setShowToast(true);

      // Refresh data
      const points = await getWellnessPoints(fitnessUserId);
      setWellnessData(prev => ({
        ...prev,
        points: points?.success ? points.points : prev.points,
      }));
    } catch (error) {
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

      if (currentPoints < 100) {
        setToastMessage(`Not enough points! You need 100 points but have ${currentPoints}.`);
        setShowToast(true);
        return;
      }

      await redeemDiscount(fitnessUserId);
      setToastMessage("✓ Discount redeemed successfully!");
      setShowToast(true);

      // Refresh data
      const points = await getWellnessPoints(fitnessUserId);
      const discounts = await getActiveDiscounts(fitnessUserId);
      setWellnessData(prev => ({
        ...prev,
        points: points?.success ? points.points : prev.points,
        discounts: discounts || prev.discounts,
      }));
    } catch (error) {
      setToastMessage("Failed to redeem discount: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitClaim = async () => {
    if (!isConnected || !account) {
      setToastMessage("Please connect your wallet first");
      setShowToast(true);
      return;
    }

    try {
      setLoading(true);
      const fitnessUserId = getUserId(account);
      await submitClaim(fitnessUserId, {
        claimAmount: 500,
        description: "Medical claim",
        discountId: 0,
      });

      setToastMessage("✓ Claim submitted successfully!");
      setShowToast(true);

      // Refresh data
      const claims = await getClaims(fitnessUserId);
      setWellnessData(prev => ({
        ...prev,
        claims: claims?.success ? claims.claims : prev.claims,
      }));
    } catch (error) {
      setToastMessage("Failed to submit claim: " + error.message);
      setShowToast(true);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container fluid className="py-4 bg-light min-vh-100">
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
        {/* Header */}
        <Row className="mb-4">
          <Col>
            <div className="d-flex justify-content-between align-items-center">
              <div>
                <h2 className="fw-bold text-primary mb-1">Welcome, {user?.name}! 👋</h2>
                <p className="text-muted small">Your health & insurance dashboard</p>
              </div>
              <WalletConnection />
            </div>
          </Col>
        </Row>

        {/* Quick Stats - Compact Grid */}
        <Row className="mb-4 g-3">
          {/* Steps Card */}
          <Col lg={3} md={6}>
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.1 }}>
              <Card className="h-100 shadow-sm border-0">
                <Card.Body className="text-center">
                  <FaWalking className="text-primary mb-2" size={32} />
                  <h5 className="fw-bold mb-1">{healthData.steps.toLocaleString()}</h5>
                  <p className="text-muted small mb-0">Steps Today</p>
                  <Badge bg="success" className="mt-2">Goal Reached!</Badge>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          {/* Workouts Card */}
          <Col lg={3} md={6}>
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.2 }}>
              <Card className="h-100 shadow-sm border-0">
                <Card.Body className="text-center">
                  <FaTrophy className="text-warning mb-2" size={32} />
                  <h5 className="fw-bold mb-1">{healthData.workouts}</h5>
                  <p className="text-muted small mb-0">Weekly Workouts</p>
                  <Badge bg="info" className="mt-2">Active Lifestyle</Badge>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          {/* Sleep Card */}
          <Col lg={3} md={6}>
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.3 }}>
              <Card className="h-100 shadow-sm border-0">
                <Card.Body className="text-center">
                  <FaShieldAlt className="text-info mb-2" size={32} />
                  <h5 className="fw-bold mb-1">{healthData.sleepHours}h</h5>
                  <p className="text-muted small mb-0">Sleep Last Night</p>
                  <Badge bg="success" className="mt-2">Healthy</Badge>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          {/* Wellness Points Card */}
          <Col lg={3} md={6}>
            <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.4 }}>
              <Card className="h-100 shadow-sm border-0 bg-primary text-white">
                <Card.Body className="text-center">
                  <FaGift className="mb-2" size={32} />
                  <h5 className="fw-bold mb-1">{wellnessData?.points?.currentBalance || 0}</h5>
                  <p className="small mb-0">Wellness Points</p>
                  <small className="opacity-75">Earned: {wellnessData?.points?.totalEarned || 0}</small>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>
        </Row>

        {/* Action Buttons - Compact */}
        <Row className="mb-4 g-3">
          <Col lg={6}>
            <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5 }}>
              <Card className="shadow-sm border-0">
                <Card.Body>
                  <h6 className="fw-bold mb-3">💪 Earn Wellness Points</h6>
                  <p className="text-muted small mb-3">Award points based on your fitness data (steps, workouts, sleep)</p>
                  <Button 
                    variant="primary" 
                    size="sm" 
                    onClick={handleAwardPoints}
                    disabled={loading || !isConnected}
                    className="w-100"
                  >
                    <FaPlus className="me-2" /> Award Points
                  </Button>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          <Col lg={6}>
            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.5 }}>
              <Card className="shadow-sm border-0">
                <Card.Body>
                  <h6 className="fw-bold mb-3">🎁 Redeem Discount</h6>
                  <p className="text-muted small mb-3">Use 100 points to get 5% premium discount on insurance</p>
                  <Button 
                    variant="success" 
                    size="sm" 
                    onClick={handleRedeemDiscount}
                    disabled={loading || !isConnected || (wellnessData?.points?.currentBalance || 0) < 100}
                    className="w-100"
                  >
                    <FaGift className="me-2" /> Redeem Now
                  </Button>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>
        </Row>

        {/* Claims & Discounts - Compact */}
        <Row className="g-3">
          <Col lg={6}>
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.6 }}>
              <Card className="shadow-sm border-0">
                <Card.Header className="bg-light border-bottom">
                  <h6 className="fw-bold mb-0">📋 Recent Claims</h6>
                </Card.Header>
                <Card.Body>
                  {wellnessData?.claims && wellnessData.claims.length > 0 ? (
                    <div className="small">
                      {wellnessData.claims.slice(0, 3).map((claim, idx) => (
                        <div key={idx} className="d-flex justify-content-between py-2 border-bottom">
                          <span>{claim.description || "Claim"}</span>
                          <Badge bg="info">${claim.claimAmount}</Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-muted small mb-0">No claims yet</p>
                  )}
                  <Button 
                    variant="outline-primary" 
                    size="sm" 
                    onClick={handleSubmitClaim}
                    disabled={loading || !isConnected}
                    className="w-100 mt-3"
                  >
                    <FaPlus className="me-2" /> Submit Claim
                  </Button>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          <Col lg={6}>
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.7 }}>
              <Card className="shadow-sm border-0">
                <Card.Header className="bg-light border-bottom">
                  <h6 className="fw-bold mb-0">🎯 Active Discounts</h6>
                </Card.Header>
                <Card.Body>
                  {wellnessData?.discounts && wellnessData.discounts.length > 0 ? (
                    <div className="small">
                      {wellnessData.discounts.slice(0, 3).map((discount, idx) => (
                        <div key={idx} className="d-flex justify-content-between py-2 border-bottom">
                          <span>{discount.name || "Discount"}</span>
                          <Badge bg="success">{discount.percentage || 5}%</Badge>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-muted small mb-0">No active discounts. Earn points to redeem!</p>
                  )}
                  <div className="mt-3 p-2 bg-light rounded">
                    <small className="text-muted">
                      <FaCheck className="me-1 text-success" /> Wallet Connected: {isConnected ? "✓" : "✗"}
                    </small>
                  </div>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>
        </Row>
      </motion.div>

      {/* Toast Notification */}
      <ToastContainer position="bottom-end" className="p-3">
        <Toast show={showToast} onClose={() => setShowToast(false)} delay={3000} autohide>
          <Toast.Body className={toastMessage.includes("✓") ? "bg-success text-white" : "bg-danger text-white"}>
            {toastMessage}
          </Toast.Body>
        </Toast>
      </ToastContainer>
    </Container>
  );
};

export default PatientDashboard;
