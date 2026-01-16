"use client"

import type React from "react"
import { createContext, useContext, useState, useEffect } from "react"
import { authApi } from "../api/api"
import { userApi } from "../api/users"

interface User {
  id: number
  email: string
  firstName: string
  lastName: string
  role: string
}

interface AuthContextType {
  user: User | null
  loading: boolean
  error: string | null
  login: (email: string, password: string) => Promise<void>
  logout: () => void
  isAuthenticated: boolean
}

const AuthContext = createContext<AuthContextType>({
  user: null,
  loading: true, // Start with loading true
  error: null,
  login: async () => {},
  logout: () => {},
  isAuthenticated: false,
})

export const useAuth = () => useContext(AuthContext)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true) // Start with loading true
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const fetchUser = async () => {
      const token = localStorage.getItem("token")
      if (token) {
        try {
          const userData = await userApi.getCurrentUser()
          setUser(userData)
        } catch (err) {
          console.error("Failed to fetch user:", err)
          logout() // Token is likely invalid or expired
        }
      }
      setLoading(false)
    }
    fetchUser()
  }, [])

  const login = async (email: string, password: string) => {
    try {
      setLoading(true)
      setError(null)
      const data = await authApi.login(email, password)
      localStorage.setItem("token", data.access_token)
      document.cookie = `token=${data.access_token}; path=/;`
      const userData = await userApi.getCurrentUser()
      setUser(userData)
    } catch (err: any) {
      console.error("Login error:", err)
      setError(err.response?.data?.detail || err.message || "Login failed.")
      throw err
    } finally {
      setLoading(false)
    }
  }

  const logout = () => {
    localStorage.removeItem("token")
    document.cookie = "token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT" // Expire cookie
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        error,
        login,
        logout,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}
