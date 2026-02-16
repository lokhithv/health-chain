import React, { useState } from "react";
import {
  Container,
  Row,
  Col,
  Card,
  Button,
  Badge,
  Table,
  Modal,
  Form,
  Tabs,
  Tab,
} from "react-bootstrap";
import { motion } from "framer-motion";
import { Line, Bar, Pie } from "react-chartjs-2";
import {
  FaUsers,
  FaFileInvoiceDollar,
  FaDollarSign,
  FaChartLine,
  FaEye,
  FaCheck,
  FaTimes,
  FaClock,
  FaShieldAlt,
  FaHandshake,
  FaUserCheck,
  FaSearch,
} from "react-icons/fa";
import { useAuth } from "../contexts/AuthContext";
import ConsentManagement from "../components/ConsentManagement";

const InsurerDashboard = () => {
  const { user } = useAuth();
  const [showClaimModal, setShowClaimModal] = useState(false);
  const [selectedClaim, setSelectedClaim] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");

  const [pendingClaims] = useState([
    {
      id: 1,
      patientName: "John Smith",
      type: "Dental Checkup",
      amount: "$150",
      date: "2024-01-15",
      fitnessVerified: true,
      riskScore: "Low",
      priority: "normal",
    },
    {
      id: 2,
      patientName: "Sarah Johnson",
      type: "Physical Therapy",
      amount: "$300",
      date: "2024-01-14",
      fitnessVerified: true,
      riskScore: "Low",
      priority: "high",
    },
    {
      id: 3,
      patientName: "Mike Wilson",
      type: "Emergency Visit",
      amount: "$1200",
      date: "2024-01-13",
      fitnessVerified: false,
      riskScore: "High",
      priority: "urgent",
    },
  ]);

  // Chart data
  const claimsChartData = {
    labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
    datasets: [
      {
        label: "Claims Processed",
        data: [45, 52, 48, 61, 55, 67],
        borderColor: "rgb(75, 192, 192)",
        backgroundColor: "rgba(75, 192, 192, 0.2)",
        tension: 0.4,
      },
      {
        label: "Claims Approved",
        data: [38, 45, 42, 54, 48, 59],
        borderColor: "rgb(54, 162, 235)",
        backgroundColor: "rgba(54, 162, 235, 0.2)",
        tension: 0.4,
      },
    ],
  };

  const riskDistributionData = {
    labels: ["Low Risk", "Medium Risk", "High Risk"],
    datasets: [
      {
        data: [65, 25, 10],
        backgroundColor: [
          "rgba(75, 192, 192, 0.8)",
          "rgba(255, 205, 86, 0.8)",
          "rgba(255, 99, 132, 0.8)",
        ],
      },
    ],
  };

  const payoutData = {
    labels: ["Q1", "Q2", "Q3", "Q4"],
    datasets: [
      {
        label: "Payouts ($M)",
        data: [2.1, 2.4, 2.2, 2.8],
        backgroundColor: "rgba(54, 162, 235, 0.8)",
      },
    ],
  };

  const handleClaimAction = (claimId, action) => {
    console.log(`${action} claim ${claimId}`);
    // In a real app, this would update the blockchain/database
  };

  const getPriorityBadgeVariant = (priority) => {
    switch (priority) {
      case "urgent":
        return "danger";
      case "high":
        return "warning";
      case "normal":
        return "info";
      default:
        return "secondary";
    }
  };

  const getRiskBadgeVariant = (risk) => {
    switch (risk) {
      case "Low":
        return "success";
      case "Medium":
        return "warning";
      case "High":
        return "danger";
      default:
        return "secondary";
    }
  };

  return (
    <Container fluid className="py-4">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
      >
        {/* Header */}
        <Row className="mb-4">
          <Col>
            <h2 className="fw-bold text-primary mb-1">Insurer Dashboard 🏢</h2>
            <p className="text-muted">
              Welcome back, {user?.name} - {user?.company}
            </p>
          </Col>
        </Row>

        {/* Stats Cards */}
        <Row className="mb-4">
          <Col lg={3} md={6} className="mb-3">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.1 }}
            >
              <Card className="stats-card card-gradient h-100">
                <Card.Body className="text-center">
                  <FaUsers className="display-4 mb-3" />
                  <h3>{user?.totalPolicies?.toLocaleString() || "1,247"}</h3>
                  <p>Active Policies</p>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          <Col lg={3} md={6} className="mb-3">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.2 }}
            >
              <Card className="stats-card card-gradient-secondary h-100">
                <Card.Body className="text-center">
                  <FaFileInvoiceDollar className="display-4 mb-3" />
                  <h3>{user?.activeClaims || 23}</h3>
                  <p>Pending Claims</p>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          <Col lg={3} md={6} className="mb-3">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.3 }}
            >
              <Card className="stats-card card-gradient-success h-100">
                <Card.Body className="text-center">
                  <FaDollarSign className="display-4 mb-3" />
                  <h3>${(user?.totalPayout / 1000000).toFixed(1) || "2.4"}M</h3>
                  <p>Total Payouts</p>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>

          <Col lg={3} md={6} className="mb-3">
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.4 }}
            >
              <Card className="stats-card card-gradient h-100">
                <Card.Body className="text-center">
                  <FaChartLine className="display-4 mb-3" />
                  <h3>{user?.riskScore || 75}</h3>
                  <p>Portfolio Score</p>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>
        </Row>

        {/* Charts Row */}
        <Row className="mb-4">
          <Col lg={8} className="mb-4">
            <Card className="chart-container">
              <Card.Header>
                <h5 className="chart-title mb-0">Claims Processing Trends</h5>
              </Card.Header>
              <Card.Body>
                <Line
                  data={claimsChartData}
                  options={{
                    responsive: true,
                    plugins: {
                      legend: {
                        position: "top",
                      },
                    },
                  }}
                />
              </Card.Body>
            </Card>
          </Col>

          <Col lg={4} className="mb-4">
            <Card className="chart-container">
              <Card.Header>
                <h5 className="chart-title mb-0">Risk Distribution</h5>
              </Card.Header>
              <Card.Body>
                <Pie
                  data={riskDistributionData}
                  options={{
                    responsive: true,
                    plugins: {
                      legend: {
                        position: "bottom",
                      },
                    },
                  }}
                />
              </Card.Body>
            </Card>
          </Col>
        </Row>

        {/* Main Content with Tabs */}
        <Row>
          <Col lg={12}>
            <Card className="card-custom">
              <Card.Header>
                <Tabs
                  activeKey={activeTab}
                  onSelect={(k) => setActiveTab(k)}
                  className="mb-0"
                >
                  <Tab
                    eventKey="overview"
                    title={
                      <span>
                        <FaChartLine className="me-2" />
                        Overview
                      </span>
                    }
                  />
                  <Tab
                    eventKey="claims"
                    title={
                      <span>
                        <FaFileInvoiceDollar className="me-2" />
                        Claims Review
                        <Badge bg="warning" className="ms-2">
                          {pendingClaims.length}
                        </Badge>
                      </span>
                    }
                  />
                  <Tab
                    eventKey="consent"
                    title={
                      <span>
                        <FaHandshake className="me-2" />
                        Consent Management
                      </span>
                    }
                  />
                </Tabs>
              </Card.Header>
              <Card.Body className="p-0">
                {activeTab === "overview" && (
                  <div className="p-3">
                    {/* Charts Row */}
                    <Row className="mb-4">
                      <Col lg={8} className="mb-4">
                        <Card className="chart-container">
                          <Card.Header>
                            <h5 className="chart-title mb-0">
                              Claims Processing Trends
                            </h5>
                          </Card.Header>
                          <Card.Body>
                            <Line
                              data={claimsChartData}
                              options={{
                                responsive: true,
                                plugins: {
                                  legend: {
                                    position: "top",
                                  },
                                },
                              }}
                            />
                          </Card.Body>
                        </Card>
                      </Col>

                      <Col lg={4} className="mb-4">
                        <Card className="chart-container">
                          <Card.Header>
                            <h5 className="chart-title mb-0">
                              Risk Distribution
                            </h5>
                          </Card.Header>
                          <Card.Body>
                            <Pie
                              data={riskDistributionData}
                              options={{
                                responsive: true,
                                plugins: {
                                  legend: {
                                    position: "bottom",
                                  },
                                },
                              }}
                            />
                          </Card.Body>
                        </Card>
                      </Col>
                    </Row>

                    <Row>
                      <Col lg={8}>
                        <Card className="card-custom">
                          <Card.Header className="d-flex justify-content-between align-items-center">
                            <h5 className="mb-0">Recent Claims Activity</h5>
                            <Button
                              size="sm"
                              variant="outline-primary"
                              onClick={() => setActiveTab("claims")}
                            >
                              View All
                            </Button>
                          </Card.Header>
                          <Card.Body>
                            <Table responsive hover>
                              <thead>
                                <tr>
                                  <th>Patient</th>
                                  <th>Type</th>
                                  <th>Amount</th>
                                  <th>Status</th>
                                  <th>Actions</th>
                                </tr>
                              </thead>
                              <tbody>
                                {pendingClaims.slice(0, 3).map((claim) => (
                                  <tr key={claim.id}>
                                    <td>{claim.patientName}</td>
                                    <td>{claim.type}</td>
                                    <td className="fw-bold">{claim.amount}</td>
                                    <td>
                                      <Badge
                                        bg={getPriorityBadgeVariant(
                                          claim.priority,
                                        )}
                                      >
                                        {claim.priority}
                                      </Badge>
                                    </td>
                                    <td>
                                      <Button
                                        size="sm"
                                        variant="outline-info"
                                        onClick={() => {
                                          setSelectedClaim(claim);
                                          setShowClaimModal(true);
                                        }}
                                      >
                                        <FaEye />
                                      </Button>
                                    </td>
                                  </tr>
                                ))}
                              </tbody>
                            </Table>
                          </Card.Body>
                        </Card>
                      </Col>

                      <Col lg={4}>
                        <Card className="chart-container">
                          <Card.Header>
                            <h5 className="chart-title mb-0">
                              Quarterly Payouts
                            </h5>
                          </Card.Header>
                          <Card.Body>
                            <Bar
                              data={payoutData}
                              options={{
                                responsive: true,
                                plugins: {
                                  legend: {
                                    position: "top",
                                  },
                                },
                              }}
                            />
                          </Card.Body>
                        </Card>

                        {/* Quick Actions */}
                        <Card className="card-custom mt-3">
                          <Card.Header>
                            <h6 className="mb-0">Quick Actions</h6>
                          </Card.Header>
                          <Card.Body>
                            <div className="d-grid gap-2">
                              <Button className="btn-gradient-primary">
                                <FaFileInvoiceDollar className="me-2" />
                                Generate Report
                              </Button>
                              <Button className="btn-gradient-secondary">
                                <FaChartLine className="me-2" />
                                Policy Analytics
                              </Button>
                              <Button
                                variant="outline-primary"
                                onClick={() => setActiveTab("consent")}
                              >
                                <FaUserCheck className="me-2" />
                                Verify Consent
                              </Button>
                            </div>
                          </Card.Body>
                        </Card>
                      </Col>
                    </Row>
                  </div>
                )}

                {activeTab === "claims" && (
                  <div className="p-3">
                    <Card className="card-custom">
                      <Card.Header className="d-flex justify-content-between align-items-center">
                        <h5 className="mb-0">Pending Claims Review</h5>
                        <div>
                          <Badge bg="warning" className="me-2">
                            {pendingClaims.length} Pending
                          </Badge>
                          <Button size="sm" variant="outline-primary">
                            Export
                          </Button>
                        </div>
                      </Card.Header>
                      <Card.Body>
                        <Table responsive hover>
                          <thead>
                            <tr>
                              <th>Patient</th>
                              <th>Type</th>
                              <th>Amount</th>
                              <th>Priority</th>
                              <th>Risk</th>
                              <th>Fitness Verified</th>
                              <th>Consent Status</th>
                              <th>Actions</th>
                            </tr>
                          </thead>
                          <tbody>
                            {pendingClaims.map((claim) => (
                              <tr key={claim.id}>
                                <td>{claim.patientName}</td>
                                <td>{claim.type}</td>
                                <td className="fw-bold">{claim.amount}</td>
                                <td>
                                  <Badge
                                    bg={getPriorityBadgeVariant(claim.priority)}
                                  >
                                    {claim.priority}
                                  </Badge>
                                </td>
                                <td>
                                  <Badge
                                    bg={getRiskBadgeVariant(claim.riskScore)}
                                  >
                                    {claim.riskScore}
                                  </Badge>
                                </td>
                                <td>
                                  {claim.fitnessVerified ? (
                                    <Badge bg="success">
                                      <FaShieldAlt className="me-1" />
                                      Verified
                                    </Badge>
                                  ) : (
                                    <Badge bg="warning">
                                      <FaClock className="me-1" />
                                      Pending
                                    </Badge>
                                  )}
                                </td>
                                <td>
                                  <Badge bg="success">
                                    <FaHandshake className="me-1" />
                                    Granted
                                  </Badge>
                                </td>
                                <td>
                                  <div className="d-flex gap-1">
                                    <Button
                                      size="sm"
                                      variant="outline-info"
                                      onClick={() => {
                                        setSelectedClaim(claim);
                                        setShowClaimModal(true);
                                      }}
                                    >
                                      <FaEye />
                                    </Button>
                                    <Button
                                      size="sm"
                                      variant="outline-success"
                                      onClick={() =>
                                        handleClaimAction(claim.id, "approve")
                                      }
                                    >
                                      <FaCheck />
                                    </Button>
                                    <Button
                                      size="sm"
                                      variant="outline-danger"
                                      onClick={() =>
                                        handleClaimAction(claim.id, "reject")
                                      }
                                    >
                                      <FaTimes />
                                    </Button>
                                  </div>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </Table>
                      </Card.Body>
                    </Card>
                  </div>
                )}

                {activeTab === "consent" && (
                  <div className="p-3">
                    <ConsentManagement userType="insurer" />
                  </div>
                )}
              </Card.Body>
            </Card>
          </Col>
        </Row>

        <Row>
          <Col lg={4} className="mb-4">
            <Card className="chart-container">
              <Card.Header>
                <h5 className="chart-title mb-0">Quarterly Payouts</h5>
              </Card.Header>
              <Card.Body>
                <Bar
                  data={payoutData}
                  options={{
                    responsive: true,
                    plugins: {
                      legend: {
                        position: "top",
                      },
                    },
                  }}
                />
              </Card.Body>
            </Card>

            {/* Quick Actions */}
            <Card className="card-custom mt-3">
              <Card.Header>
                <h6 className="mb-0">Quick Actions</h6>
              </Card.Header>
              <Card.Body>
                <div className="d-grid gap-2">
                  <Button className="btn-gradient-primary">
                    Generate Report
                  </Button>
                  <Button className="btn-gradient-secondary">
                    Policy Analytics
                  </Button>
                  <Button variant="outline-primary">Risk Assessment</Button>
                </div>
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </motion.div>

      {/* Claim Details Modal */}
      <Modal
        show={showClaimModal}
        onHide={() => setShowClaimModal(false)}
        size="lg"
      >
        <Modal.Header closeButton>
          <Modal.Title>Claim Details</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          {selectedClaim && (
            <div>
              <Row>
                <Col md={6}>
                  <h6>Patient Information</h6>
                  <p>
                    <strong>Name:</strong> {selectedClaim.patientName}
                  </p>
                  <p>
                    <strong>Risk Score:</strong>
                    <Badge
                      bg={getRiskBadgeVariant(selectedClaim.riskScore)}
                      className="ms-2"
                    >
                      {selectedClaim.riskScore}
                    </Badge>
                  </p>
                </Col>
                <Col md={6}>
                  <h6>Claim Information</h6>
                  <p>
                    <strong>Type:</strong> {selectedClaim.type}
                  </p>
                  <p>
                    <strong>Amount:</strong> {selectedClaim.amount}
                  </p>
                  <p>
                    <strong>Date:</strong> {selectedClaim.date}
                  </p>
                </Col>
              </Row>

              <hr />

              <h6>Fitness Verification Status</h6>
              {selectedClaim.fitnessVerified ? (
                <div className="alert alert-success">
                  <FaShieldAlt className="me-2" />
                  Patient's fitness data has been verified on the blockchain.
                  This claim is eligible for premium discounts.
                </div>
              ) : (
                <div className="alert alert-warning">
                  <FaClock className="me-2" />
                  Fitness verification pending. Standard processing applies.
                </div>
              )}

              <h6>Recommendation</h6>
              <p className="text-muted">
                Based on the patient's health data and risk profile, this claim
                appears to be legitimate and within expected parameters for the
                policy type.
              </p>
            </div>
          )}
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowClaimModal(false)}>
            Close
          </Button>
          <Button
            variant="danger"
            onClick={() => {
              handleClaimAction(selectedClaim?.id, "reject");
              setShowClaimModal(false);
            }}
          >
            <FaTimes className="me-1" />
            Reject
          </Button>
          <Button
            className="btn-gradient-success"
            onClick={() => {
              handleClaimAction(selectedClaim?.id, "approve");
              setShowClaimModal(false);
            }}
          >
            <FaCheck className="me-1" />
            Approve
          </Button>
        </Modal.Footer>
      </Modal>
    </Container>
  );
};

export default InsurerDashboard;
