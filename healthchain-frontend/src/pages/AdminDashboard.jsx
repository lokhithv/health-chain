import React, { useState } from 'react'
import { Container, Row, Col, Card, Button, Badge, Table, Modal, Form, Alert } from 'react-bootstrap'
import { motion } from 'framer-motion'
import { Line, Bar, Doughnut } from 'react-chartjs-2'
import { 
  FaUsers, 
  FaServer, 
  FaCubes, 
  FaChartLine,
  FaUserShield,
  FaCog,
  FaDatabase,
  FaExclamationTriangle,
  FaCheckCircle,
  FaTimesCircle,
  FaEye
} from 'react-icons/fa'
import { useAuth } from '../contexts/AuthContext'

const AdminDashboard = () => {
  const { user } = useAuth()
  const [showSystemModal, setShowSystemModal] = useState(false)
  const [showUserModal, setShowUserModal] = useState(false)

  const [systemStats] = useState({
    uptime: '99.9%',
    activeUsers: 8547,
    totalTransactions: 156834,
    blockchainHealth: 'Optimal'
  })

  const [recentActivity] = useState([
    { id: 1, action: 'User Registration', user: 'john.doe@email.com', timestamp: '2 minutes ago', status: 'success' },
    { id: 2, action: 'Claim Processed', user: 'sarah.j@email.com', timestamp: '5 minutes ago', status: 'success' },
    { id: 3, action: 'Wallet Connection', user: '0x1234...5678', timestamp: '8 minutes ago', status: 'success' },
    { id: 4, action: 'Failed Login Attempt', user: 'unknown@domain.com', timestamp: '12 minutes ago', status: 'warning' },
    { id: 5, action: 'Smart Contract Deploy', user: 'system', timestamp: '1 hour ago', status: 'info' }
  ])

  const [userStats] = useState([
    { role: 'Patient', count: 7234, percentage: 84.7 },
    { role: 'Insurer', count: 1145, percentage: 13.4 },
    { role: 'Admin', count: 168, percentage: 1.9 }
  ])

  // Chart data
  const userGrowthData = {
    labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
    datasets: [
      {
        label: 'New Users',
        data: [234, 456, 378, 567, 689, 834],
        borderColor: 'rgb(75, 192, 192)',
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        tension: 0.4
      },
      {
        label: 'Active Users',
        data: [1234, 1456, 1378, 1567, 1689, 1834],
        borderColor: 'rgb(54, 162, 235)',
        backgroundColor: 'rgba(54, 162, 235, 0.2)',
        tension: 0.4
      }
    ]
  }

  const transactionData = {
    labels: ['Smart Contract', 'Claims Processing', 'Wallet Transactions', 'Data Verification'],
    datasets: [
      {
        data: [45, 30, 15, 10],
        backgroundColor: [
          'rgba(255, 99, 132, 0.8)',
          'rgba(54, 162, 235, 0.8)',
          'rgba(255, 205, 86, 0.8)',
          'rgba(75, 192, 192, 0.8)'
        ]
      }
    ]
  }

  const systemPerformanceData = {
    labels: ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'],
    datasets: [
      {
        label: 'CPU Usage %',
        data: [25, 35, 45, 55, 48, 32],
        backgroundColor: 'rgba(255, 99, 132, 0.8)',
      },
      {
        label: 'Memory Usage %',
        data: [40, 45, 50, 60, 55, 48],
        backgroundColor: 'rgba(54, 162, 235, 0.8)',
      },
      {
        label: 'Network I/O %',
        data: [20, 25, 35, 40, 35, 28],
        backgroundColor: 'rgba(75, 192, 192, 0.8)',
      }
    ]
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'success': return <FaCheckCircle className="text-success" />
      case 'warning': return <FaExclamationTriangle className="text-warning" />
      case 'error': return <FaTimesCircle className="text-danger" />
      default: return <FaEye className="text-info" />
    }
  }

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
            <h2 className="fw-bold text-primary mb-1">System Administration ⚙️</h2>
            <p className="text-muted">Welcome back, {user?.name} - Platform Administrator</p>
          </Col>
        </Row>

        {/* System Status Alert */}
        <Row className="mb-4">
          <Col>
            <Alert variant="success" className="alert-custom">
              <div className="d-flex align-items-center">
                <FaCheckCircle className="me-2" />
                <div className="flex-grow-1">
                  <strong>System Status: All Services Operational</strong>
                  <div className="mt-1">
                    <small>Last updated: {new Date().toLocaleString()}</small>
                  </div>
                </div>
                <Badge bg="success" className="ms-2">99.9% Uptime</Badge>
              </div>
            </Alert>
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
                  <h3>{systemStats.activeUsers.toLocaleString()}</h3>
                  <p>Active Users</p>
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
                  <FaCubes className="display-4 mb-3" />
                  <h3>{systemStats.totalTransactions.toLocaleString()}</h3>
                  <p>Total Transactions</p>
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
                  <FaServer className="display-4 mb-3" />
                  <h3>{systemStats.uptime}</h3>
                  <p>System Uptime</p>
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
                  <h3>A+</h3>
                  <p>Health Score</p>
                </Card.Body>
              </Card>
            </motion.div>
          </Col>
        </Row>

        {/* Charts Row */}
        <Row className="mb-4">
          <Col lg={8} className="mb-4">
            <Card className="chart-container">
              <Card.Header className="d-flex justify-content-between align-items-center">
                <h5 className="chart-title mb-0">User Growth & Activity</h5>
                <Button size="sm" variant="outline-primary">Export Data</Button>
              </Card.Header>
              <Card.Body>
                <Line data={userGrowthData} options={{
                  responsive: true,
                  plugins: {
                    legend: {
                      position: 'top'
                    }
                  }
                }} />
              </Card.Body>
            </Card>
          </Col>
          
          <Col lg={4} className="mb-4">
            <Card className="chart-container">
              <Card.Header>
                <h5 className="chart-title mb-0">Transaction Types</h5>
              </Card.Header>
              <Card.Body>
                <Doughnut data={transactionData} options={{
                  responsive: true,
                  plugins: {
                    legend: {
                      position: 'bottom'
                    }
                  }
                }} />
              </Card.Body>
            </Card>
          </Col>
        </Row>

        {/* System Management */}
        <Row className="mb-4">
          <Col lg={8} className="mb-4">
            <Card className="card-custom">
              <Card.Header className="d-flex justify-content-between align-items-center">
                <h5 className="mb-0">Recent System Activity</h5>
                <Button size="sm" variant="outline-primary">View Logs</Button>
              </Card.Header>
              <Card.Body>
                <Table responsive hover>
                  <thead>
                    <tr>
                      <th>Status</th>
                      <th>Action</th>
                      <th>User/Entity</th>
                      <th>Timestamp</th>
                    </tr>
                  </thead>
                  <tbody>
                    {recentActivity.map((activity) => (
                      <tr key={activity.id}>
                        <td>{getStatusIcon(activity.status)}</td>
                        <td>{activity.action}</td>
                        <td className="text-muted">{activity.user}</td>
                        <td>{activity.timestamp}</td>
                      </tr>
                    ))}
                  </tbody>
                </Table>
              </Card.Body>
            </Card>
          </Col>
          
          <Col lg={4} className="mb-4">
            <Card className="card-custom mb-3">
              <Card.Header>
                <h6 className="mb-0">User Distribution</h6>
              </Card.Header>
              <Card.Body>
                {userStats.map((stat, index) => (
                  <div key={index} className="mb-3">
                    <div className="d-flex justify-content-between align-items-center mb-1">
                      <span>{stat.role}</span>
                      <Badge bg="primary">{stat.count.toLocaleString()}</Badge>
                    </div>
                    <div className="progress progress-custom">
                      <div 
                        className="progress-bar progress-bar-custom" 
                        style={{ width: `${stat.percentage}%` }}
                      ></div>
                    </div>
                    <small className="text-muted">{stat.percentage}%</small>
                  </div>
                ))}
              </Card.Body>
            </Card>
            
            {/* Quick Actions */}
            <Card className="card-custom">
              <Card.Header>
                <h6 className="mb-0">Quick Actions</h6>
              </Card.Header>
              <Card.Body>
                <div className="d-grid gap-2">
                  <Button 
                    className="btn-gradient-primary"
                    onClick={() => setShowSystemModal(true)}
                  >
                    <FaCog className="me-2" />
                    System Config
                  </Button>
                  <Button 
                    className="btn-gradient-secondary"
                    onClick={() => setShowUserModal(true)}
                  >
                    <FaUserShield className="me-2" />
                    User Management
                  </Button>
                  <Button variant="outline-primary">
                    <FaDatabase className="me-2" />
                    Database Backup
                  </Button>
                </div>
              </Card.Body>
            </Card>
          </Col>
        </Row>

        {/* System Performance */}
        <Row>
          <Col lg={12} className="mb-4">
            <Card className="chart-container">
              <Card.Header className="d-flex justify-content-between align-items-center">
                <h5 className="chart-title mb-0">System Performance Monitor</h5>
                <div>
                  <Badge bg="success" className="me-2">CPU: Normal</Badge>
                  <Badge bg="success" className="me-2">Memory: Normal</Badge>
                  <Badge bg="success">Network: Normal</Badge>
                </div>
              </Card.Header>
              <Card.Body>
                <Bar data={systemPerformanceData} options={{
                  responsive: true,
                  plugins: {
                    legend: {
                      position: 'top'
                    }
                  },
                  scales: {
                    y: {
                      beginAtZero: true,
                      max: 100
                    }
                  }
                }} />
              </Card.Body>
            </Card>
          </Col>
        </Row>
      </motion.div>

      {/* System Config Modal */}
      <Modal show={showSystemModal} onHide={() => setShowSystemModal(false)} size="lg">
        <Modal.Header closeButton>
          <Modal.Title>System Configuration</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <Form>
            <Row>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label>Max Users Per Hour</Form.Label>
                  <Form.Control type="number" defaultValue="1000" />
                </Form.Group>
              </Col>
              <Col md={6}>
                <Form.Group className="mb-3">
                  <Form.Label>Transaction Limit</Form.Label>
                  <Form.Control type="number" defaultValue="10000" />
                </Form.Group>
              </Col>
            </Row>
            
            <Form.Group className="mb-3">
              <Form.Check 
                type="checkbox" 
                label="Enable automatic backup" 
                defaultChecked 
              />
            </Form.Group>
            
            <Form.Group className="mb-3">
              <Form.Check 
                type="checkbox" 
                label="Maintenance mode" 
              />
            </Form.Group>
            
            <Form.Group className="mb-3">
              <Form.Check 
                type="checkbox" 
                label="Debug logging" 
                defaultChecked 
              />
            </Form.Group>
          </Form>
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowSystemModal(false)}>
            Cancel
          </Button>
          <Button className="btn-gradient-primary">
            Save Changes
          </Button>
        </Modal.Footer>
      </Modal>

      {/* User Management Modal */}
      <Modal show={showUserModal} onHide={() => setShowUserModal(false)} size="xl">
        <Modal.Header closeButton>
          <Modal.Title>User Management</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          <div className="mb-3 d-flex justify-content-between align-items-center">
            <Form.Control 
              type="search" 
              placeholder="Search users..." 
              className="me-3"
              style={{ maxWidth: '300px' }}
            />
            <Button className="btn-gradient-primary">
              <FaUsers className="me-1" />
              Add User
            </Button>
          </div>
          
          <Table responsive striped hover>
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Last Login</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>John Smith</td>
                <td>john@example.com</td>
                <td><Badge bg="primary">Patient</Badge></td>
                <td><Badge bg="success">Active</Badge></td>
                <td>2 hours ago</td>
                <td>
                  <Button size="sm" variant="outline-primary" className="me-1">
                    <FaEye />
                  </Button>
                  <Button size="sm" variant="outline-warning">
                    <FaCog />
                  </Button>
                </td>
              </tr>
              <tr>
                <td>Sarah Johnson</td>
                <td>sarah@insurance.com</td>
                <td><Badge bg="success">Insurer</Badge></td>
                <td><Badge bg="success">Active</Badge></td>
                <td>1 day ago</td>
                <td>
                  <Button size="sm" variant="outline-primary" className="me-1">
                    <FaEye />
                  </Button>
                  <Button size="sm" variant="outline-warning">
                    <FaCog />
                  </Button>
                </td>
              </tr>
            </tbody>
          </Table>
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowUserModal(false)}>
            Close
          </Button>
        </Modal.Footer>
      </Modal>
    </Container>
  )
}

export default AdminDashboard
