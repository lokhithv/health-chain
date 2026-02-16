import { useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  FaShieldAlt,
  FaHeartbeat,
  FaWallet,
  FaChartLine,
  FaCheckCircle,
  FaArrowRight,
  FaRocket,
  FaLock,
  FaCertificate,
  FaPlay,
  FaTimes
} from 'react-icons/fa'
import '../assets/styles/landing.css'

const Landing = () => {
  const [videoOpen, setVideoOpen] = useState(false)

  const features = [
    {
      icon: <FaShieldAlt />,
      title: 'Blockchain Security',
      description: 'Secure, immutable health records protected by blockchain technology and smart contracts.'
    },
    {
      icon: <FaHeartbeat />,
      title: 'Health Data Integration',
      description: 'Connect with Google Fit, Fitbit, and Apple Health for real-time fitness tracking.'
    },
    {
      icon: <FaWallet />,
      title: 'MetaMask Integration',
      description: 'Seamless wallet connection for secure blockchain transactions and identity verification.'
    },
    {
      icon: <FaChartLine />,
      title: 'Wellness Rewards',
      description: 'Earn points for healthy living and redeem them for insurance discounts.'
    }
  ]

  const stats = [
    { value: '8,547', label: 'Active Users' },
    { value: '156K+', label: 'Transactions' },
    { value: '99.9%', label: 'Uptime' },
    { value: '50+', label: 'Partners' }
  ]

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.2
      }
    }
  }

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.6 }
    }
  }

  return (
    <div className="landing-page">
      {/* Hero Section */}
      <section className="hero">
        <div className="hero-container">
          <motion.div
            className="hero-content"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8 }}
          >
            <div className="hero-badge">
              <FaRocket /> Revolutionizing Healthcare
            </div>
            <h1 className="hero-title">
              Revolutionizing Health Insurance with Blockchain
            </h1>
            <p className="hero-subtitle">
              Connect your fitness devices, verify your health data on the blockchain, and get rewarded for healthy living with transparent, automated insurance claims.
            </p>
            <div className="hero-actions">
              <Link to="/register" className="btn btn-primary btn-lg">
                Get Started Free
                <FaArrowRight />
              </Link>
              <button 
                onClick={() => setVideoOpen(true)}
                className="btn btn-outline btn-lg"
              >
                <FaPlay /> Watch Demo
              </button>
            </div>
            <p className="hero-note">✓ No credit card required • ✓ Free forever plan available</p>
          </motion.div>

          <motion.div
            className="hero-visual"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.8, delay: 0.2 }}
          >
            <div className="hero-graphic">
              <div className="graphic-circle graphic-circle-1"></div>
              <div className="graphic-circle graphic-circle-2"></div>
              <div className="graphic-circle graphic-circle-3"></div>
              <div className="graphic-icon">💚</div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="stats-section">
        <div className="stats-container">
          {stats.map((stat, index) => (
            <motion.div
              key={index}
              className="stat-item"
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: index * 0.1 }}
              viewport={{ once: true }}
            >
              <div className="stat-value">{stat.value}</div>
              <div className="stat-label">{stat.label}</div>
            </motion.div>
          ))}
        </div>
      </section>

      {/* Features Section */}
      <section className="features-section">
        <div className="features-container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2>Why Choose HealthChain?</h2>
            <p>Experience the future of health insurance with our blockchain-powered platform</p>
          </motion.div>

          <motion.div
            className="features-grid"
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            {features.map((feature, index) => (
              <motion.div
                key={index}
                className="feature-card"
                variants={itemVariants}
              >
                <div className="feature-icon">{feature.icon}</div>
                <h3>{feature.title}</h3>
                <p>{feature.description}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* How It Works Section */}
      <section className="how-it-works">
        <div className="how-it-works-container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2>How It Works</h2>
            <p>Simple steps to transform your health insurance experience</p>
          </motion.div>

          <motion.div
            className="steps-grid"
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            {[
              {
                number: '01',
                title: 'Connect Your Wallet',
                description: 'Link your MetaMask wallet to create a secure blockchain identity'
              },
              {
                number: '02',
                title: 'Link Fitness Devices',
                description: 'Connect your Fitbit, Apple Watch, or Google Fit account'
              },
              {
                number: '03',
                title: 'Earn Wellness Points',
                description: 'Get rewarded for achieving daily fitness goals and healthy habits'
              },
              {
                number: '04',
                title: 'Redeem Benefits',
                description: 'Use your points to get insurance discounts and premium benefits'
              }
            ].map((step, index) => (
              <motion.div
                key={index}
                className="step-card"
                variants={itemVariants}
              >
                <div className="step-number">{step.number}</div>
                <h3>{step.title}</h3>
                <p>{step.description}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>



      {/* Security Section */}
      <section className="security-section">
        <div className="security-container">
          <motion.div
            className="section-header"
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2>Enterprise-Grade Security</h2>
            <p>Your data is protected with the latest security standards</p>
          </motion.div>

          <motion.div
            className="security-grid"
            variants={containerVariants}
            initial="hidden"
            whileInView="visible"
            viewport={{ once: true }}
          >
            {[
              { icon: <FaLock />, title: 'End-to-End Encryption', desc: 'Military-grade encryption for all data' },
              { icon: <FaShieldAlt />, title: 'Blockchain Security', desc: 'Immutable records on distributed ledger' },
              { icon: <FaCertificate />, title: 'HIPAA Compliant', desc: 'Full compliance with healthcare regulations' },
              { icon: <FaCheckCircle />, title: 'Regular Audits', desc: 'Third-party security audits quarterly' }
            ].map((item, index) => (
              <motion.div
                key={index}
                className="security-item"
                variants={itemVariants}
              >
                <div className="security-icon">{item.icon}</div>
                <h4>{item.title}</h4>
                <p>{item.desc}</p>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="cta-section">
        <div className="cta-container">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2>Ready to Transform Your Health Insurance?</h2>
            <p>Join thousands of users already benefiting from blockchain-powered health insurance</p>
            <div className="cta-actions">
              <Link to="/register" className="btn btn-primary btn-lg">
                Create Account
              </Link>
              <Link to="/login" className="btn btn-outline btn-lg">
                Sign In
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Video Modal */}
      {videoOpen && (
        <div className="video-modal" onClick={() => setVideoOpen(false)}>
          <div className="video-content" onClick={(e) => e.stopPropagation()}>
            <button className="video-close" onClick={() => setVideoOpen(false)}>
              <FaTimes />
            </button>
            <div className="video-placeholder">
              <FaPlay /> Demo Video Coming Soon
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default Landing
