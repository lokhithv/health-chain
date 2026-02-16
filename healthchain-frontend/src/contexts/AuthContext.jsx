import React, { createContext, useContext, useState, useEffect } from 'react'

const AuthContext = createContext()

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)
  
  // Function to update user state
  const updateUser = (userData) => {
    setUser(userData)
    localStorage.setItem('healthchain_user', JSON.stringify(userData))
  }

  // Check for existing session on component mount
  useEffect(() => {
    const savedUser = localStorage.getItem('healthchain_user')
    if (savedUser) {
      try {
        const userData = JSON.parse(savedUser)
        setUser(userData)
        setIsAuthenticated(true)
      } catch (error) {
        console.error('Error parsing saved user data:', error)
        localStorage.removeItem('healthchain_user')
      }
    }
    setIsLoading(false)
  }, [])

  // Login function - now supports both email and name-based login
  const login = async (emailOrName, password, role) => {
    setIsLoading(true)
    try {
      // Call our authentication API
      const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
      const response = await fetch(`${FITNESS_API_URL}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          name: emailOrName, // Use name for authentication
          password: password
        })
      })

      const result = await response.json()

      if (result.success) {
        // Map fitness user data to our app user structure
        const userData = {
          id: result.user.id,
          email: emailOrName, // Keep for compatibility
          role: role, // Use the selected role from frontend
          name: result.user.name,
          fitnessProfile: result.user.profile,
          fitnessLevel: result.user.fitnessLevel,
          profilePicture: getProfilePictureByRole(role),
          joinDate: new Date().toISOString(),
          lastLogin: new Date().toISOString(),
          token: result.token,
          currentFitnessData: result.currentFitnessData,
          ...getRoleSpecificData(role)
        }

        // Save user data and token
        localStorage.setItem('healthchain_user', JSON.stringify(userData))
        localStorage.setItem('healthchain_token', result.token)
        setUser(userData)
        setIsAuthenticated(true)

        return { success: true, user: userData }
      } else {
        return { success: false, error: result.error || 'Login failed' }
      }
    } catch (error) {
      console.error('Login error:', error)
      return { success: false, error: 'Connection error. Please check if the fitness API is running.' }
    } finally {
      setIsLoading(false)
    }
  }

  // Register function
  const register = async (formData) => {
    setIsLoading(true)
    try {
      // TODO: Replace with actual API call to registration service
      await new Promise(resolve => setTimeout(resolve, 1000))

      const userData = {
        id: Math.random().toString(36).substr(2, 9),
        email: formData.email,
        role: formData.role,
        name: formData.name,
        profilePicture: getProfilePictureByRole(formData.role),
        joinDate: new Date().toISOString(),
        lastLogin: new Date().toISOString(),
        ...getRoleSpecificData(formData.role)
      }

      localStorage.setItem('healthchain_user', JSON.stringify(userData))
      setUser(userData)
      setIsAuthenticated(true)

      return { success: true, user: userData }
    } catch (error) {
      console.error('Registration error:', error)
      return { success: false, error: 'Registration failed. Please try again.' }
    } finally {
      setIsLoading(false)
    }
  }

  // Logout function
  const logout = async () => {
    try {
      // Call logout API if token exists
      const token = localStorage.getItem('healthchain_token')
      if (token) {
        const FITNESS_API_URL = import.meta.env.VITE_FITNESS_API_URL || 'http://localhost:3001';
        await fetch(`${FITNESS_API_URL}/api/auth/logout`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
          }
        })
      }
    } catch (error) {
      console.error('Logout API error:', error)
    } finally {
      // Always clear local storage and state
      localStorage.removeItem('healthchain_user')
      localStorage.removeItem('healthchain_token')
      setUser(null)
      setIsAuthenticated(false)
    }
  }

  // Update user profile
  const updateProfile = async (updateData) => {
    if (!user) return { success: false, error: 'User not authenticated' }

    try {
      const updatedUser = { ...user, ...updateData, lastUpdated: new Date().toISOString() }
      localStorage.setItem('healthchain_user', JSON.stringify(updatedUser))
      setUser(updatedUser)
      return { success: true, user: updatedUser }
    } catch (error) {
      console.error('Profile update error:', error)
      return { success: false, error: 'Failed to update profile' }
    }
  }

  // Check if user has required role
  const hasRole = (requiredRole) => {
    return user && user.role === requiredRole
  }

  // Check if user has any of the required roles
  const hasAnyRole = (roles) => {
    return user && roles.includes(user.role)
  }

  // Helper function to get name by role
  const getNameByRole = (role) => {
    const names = {
      patient: 'John Doe',
      insurer: 'Sarah Johnson',
      admin: 'Admin User'
    }
    return names[role] || 'User'
  }

  // Helper function to get profile picture by role
  const getProfilePictureByRole = (role) => {
    const pictures = {
      patient: '👤',
      insurer: '🏢',
      admin: '⚙️'
    }
    return pictures[role] || '👤'
  }

  // Helper function to get role-specific data
  const getRoleSpecificData = (role) => {
    switch (role) {
      case 'patient':
        return {
          healthScore: Math.floor(Math.random() * 100) + 1,
          stepsToday: Math.floor(Math.random() * 10000) + 5000,
          activePolicies: Math.floor(Math.random() * 3) + 1,
          totalClaims: Math.floor(Math.random() * 10),
          rewardsEarned: Math.floor(Math.random() * 500) + 100,
          fitnessDevices: ['Apple Watch', 'Fitbit Charge 5'],
          preferences: {
            notifications: true,
            shareData: true,
            autoSync: true
          }
        }
      case 'insurer':
        return {
          company: 'HealthGuard Insurance',
          totalPolicies: Math.floor(Math.random() * 1000) + 500,
          activeClaims: Math.floor(Math.random() * 50) + 10,
          approvedClaims: Math.floor(Math.random() * 200) + 100,
          totalPayout: Math.floor(Math.random() * 1000000) + 500000,
          riskScore: Math.floor(Math.random() * 100) + 1,
          department: 'Claims Processing'
        }
      case 'admin':
        return {
          systemHealth: 'Optimal',
          totalUsers: Math.floor(Math.random() * 10000) + 5000,
          totalTransactions: Math.floor(Math.random() * 100000) + 50000,
          systemUptime: '99.9%',
          permissions: ['user_management', 'system_config', 'analytics', 'blockchain_ops']
        }
      default:
        return {}
    }
  }

  const value = {
    user,
    isAuthenticated,
    isLoading,
    login,
    register,
    logout,
    updateProfile,
    hasRole,
    hasAnyRole
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
