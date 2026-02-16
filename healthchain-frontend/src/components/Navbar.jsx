import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { FaHeartbeat, FaBars, FaTimes, FaSignOutAlt, FaUser } from 'react-icons/fa'
import RabbyButton from './Web3ModalButton'
import '../assets/styles/navbar.css'

const Navbar = () => {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/')
  }

  const getDashboardLink = () => {
    if (!user) return '/'
    switch (user.role) {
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
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/" className="navbar-brand">
          <FaHeartbeat className="brand-icon" />
          <span>HealthChain</span>
        </Link>

        <button
          className="mobile-menu-toggle"
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        >
          {mobileMenuOpen ? <FaTimes /> : <FaBars />}
        </button>

        <div className={`navbar-menu ${mobileMenuOpen ? 'active' : ''}`}>
          <ul className="navbar-nav">
            <li><Link to="/">Home</Link></li>
            {isAuthenticated && (
              <li><Link to={getDashboardLink()}>Dashboard</Link></li>
            )}
            <li><a href="#features">Features</a></li>
            <li><a href="#about">About</a></li>
          </ul>

          <div className="navbar-actions">
            <RabbyButton />
            {isAuthenticated ? (
              <>
                <div className="user-info">
                  <FaUser className="user-icon" />
                  <span className="user-name">{user?.name}</span>
                </div>
                <button onClick={handleLogout} className="btn btn-outline btn-sm">
                  <FaSignOutAlt />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="btn btn-outline btn-sm">
                  Sign In
                </Link>
                <Link to="/register" className="btn btn-primary btn-sm">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
