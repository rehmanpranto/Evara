/**
 * Types for the application
 */

export type UserRole = 'user' | 'organizer' | 'admin'
export type EventType = 'Music' | 'Tech' | 'Business' | 'Sports' | 'Education' | 'Art' | 'Food' | 'Networking' | 'Other'
export type EventStatus = 'draft' | 'published' | 'cancelled' | 'completed'
export type TicketType = 'Free' | 'Standard' | 'VIP'
export type PaymentMethod = 'bKash' | 'Nagad' | 'Rocket'
export type PaymentStatus = 'pending' | 'completed' | 'failed' | 'refunded'
export type SubscriptionPlan = 'free' | 'pro' | 'premium'

export interface User {
  id: string
  email: string
  name: string
  phone?: string
  role: UserRole
  avatar_url?: string
  bio?: string
  created_at: string
}

export interface Event {
  id: string
  title: string
  description: string
  event_type: EventType
  date_time: string
  end_datetime?: string
  location: string
  location_lat?: number
  location_lng?: number
  is_online: boolean
  online_url?: string
  price: number
  currency: string
  capacity: number
  tickets_sold: number
  status: EventStatus
  is_promoted: boolean
  image_url?: string
  tags?: string[]
  organizer_id: string
  organizer_name?: string
  organizer_avatar?: string
  created_at: string
  updated_at: string
}

export interface Ticket {
  id: string
  event_id: string
  event_title?: string
  event_date?: string
  event_location?: string
  event_image?: string
  user_id: string
  ticket_type: TicketType
  quantity: number
  total_price: number
  payment_status: PaymentStatus
  payment_method?: PaymentMethod
  qr_code: string
  attendee_name?: string
  attendee_email?: string
  attendee_phone?: string
  is_checked_in: boolean
  checked_in_at?: string
  created_at: string
}

export interface Payment {
  id: string
  user_id: string
  amount: number
  commission: number
  net_amount: number
  payment_method: PaymentMethod
  transaction_id?: string
  status: PaymentStatus
  event_id?: string
  event_title?: string
  ticket_id?: string
  created_at: string
  updated_at: string
}

export interface Subscription {
  id: string
  user_id: string
  plan: SubscriptionPlan
  status: string
  start_date: string
  end_date: string
  created_at: string
}

export interface Review {
  id: string
  event_id: string
  user_id: string
  user_name?: string
  user_avatar?: string
  rating: number
  comment?: string
  created_at: string
}

export interface OrganizerAnalytics {
  total_events: number
  total_tickets_sold: number
  total_revenue: number
  total_attendees: number
  upcoming_events: number
  completed_events: number
}

export interface EventFilter {
  event_type?: EventType
  is_free?: boolean
  price_min?: number
  price_max?: number
  date_from?: string
  date_to?: string
  search?: string
  location?: string
  status?: EventStatus
  limit?: number
  offset?: number
}

export interface PaginatedResponse<T> {
  data: T[]
  total: number
  page: number
  limit: number
  has_more: boolean
}

export interface ApiResponse<T> {
  data?: T
  message?: string
  success?: boolean
}
