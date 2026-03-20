/**
 * Supabase Client for frontend
 */
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!

export const supabase = createClient(supabaseUrl, supabaseAnonKey, {
  auth: {
    autoRefreshToken: true,
    persistSession: true,
    detectSessionInUrl: true,
  },
})

/**
 * API client for backend communication
 */
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

export const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      if (typeof window !== 'undefined') {
        localStorage.removeItem('access_token')
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api

/**
 * API endpoints helpers
 */
export const endpoints = {
  // Auth
  login: '/auth/login',
  register: '/auth/register',
  logout: '/auth/logout',
  me: '/auth/me',
  
  // Events
  events: '/events',
  event: (id: string) => `/events/${id}`,
  trendingEvents: '/events/trending',
  nearbyEvents: '/events/nearby',
  myEvents: '/events/organizer/my-events',
  saveEvent: (id: string) => `/events/${id}/save`,
  
  // Tickets
  purchaseTicket: '/tickets/purchase',
  myTickets: '/tickets/my-tickets',
  ticket: (id: string) => `/tickets/${id}`,
  ticketQR: (id: string) => `/tickets/${id}/qr`,
  checkIn: (id: string) => `/tickets/${id}/check-in`,
  verifyQR: '/tickets/verify-qr',
  eventTickets: (id: string) => `/tickets/event/${id}`,
  
  // Payments
  createPayment: '/payments/create',
  payment: (id: string) => `/payments/${id}`,
  myPayments: '/payments/user/my-payments',
  refund: (id: string) => `/payments/${id}/refund`,
  
  // User
  profile: '/auth/profile',
}
