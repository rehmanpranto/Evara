"""
Supabase service for database operations
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from supabase import Client
from app.models.schemas import (
    EventCreate, EventUpdate, EventFilter, EventStatus,
    TicketPurchase, TicketType, PaymentMethod, PaymentStatus,
    SubscriptionPlan
)
import pytz
from app.core.config import settings


class SupabaseService:
    """Service class for Supabase database operations"""
    
    def __init__(self, supabase: Client):
        self.supabase = supabase
        self.timezone = pytz.timezone(settings.DEFAULT_TIMEZONE)
    
    # ============== USER OPERATIONS ==============
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile by ID"""
        try:
            response = self.supabase.table("profiles").select("*").eq("id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user profile: {e}")
            return None
    
    async def update_user_profile(self, user_id: str, data: Dict) -> Optional[Dict]:
        """Update user profile"""
        try:
            response = self.supabase.table("profiles").update(data).eq("id", user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating user profile: {e}")
            return None
    
    async def get_user_role(self, user_id: str) -> Optional[str]:
        """Get user role"""
        profile = await self.get_user_profile(user_id)
        return profile.get("role") if profile else None
    
    # ============== EVENT OPERATIONS ==============
    
    async def create_event(self, event: EventCreate, organizer_id: str, image_url: Optional[str] = None) -> Optional[Dict]:
        """Create a new event"""
        try:
            event_data = {
                "organizer_id": organizer_id,
                "title": event.title,
                "description": event.description,
                "event_type": event.event_type.value,
                "date_time": event.date_time.isoformat(),
                "end_datetime": event.end_datetime.isoformat() if event.end_datetime else None,
                "location": event.location,
                "location_lat": event.location_lat,
                "location_lng": event.location_lng,
                "is_online": event.is_online,
                "online_url": event.online_url,
                "price": event.price,
                "currency": event.currency,
                "capacity": event.capacity,
                "status": event.status.value,
                "is_promoted": event.is_promoted,
                "tags": event.tags or [],
                "image_url": image_url,
            }
            
            response = self.supabase.table("events").insert(event_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating event: {e}")
            return None
    
    async def get_event(self, event_id: str) -> Optional[Dict]:
        """Get event by ID with organizer info"""
        try:
            response = self.supabase.table("events").select("""
                *,
                profiles:organizer_id (
                    id,
                    name,
                    avatar_url
                )
            """).eq("id", event_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting event: {e}")
            return None
    
    async def update_event(self, event_id: str, data: EventUpdate) -> Optional[Dict]:
        """Update an event"""
        try:
            update_data = {}
            if data.title:
                update_data["title"] = data.title
            if data.description:
                update_data["description"] = data.description
            if data.event_type:
                update_data["event_type"] = data.event_type.value
            if data.date_time:
                update_data["date_time"] = data.date_time.isoformat()
            if data.end_datetime:
                update_data["end_datetime"] = data.end_datetime.isoformat()
            if data.location:
                update_data["location"] = data.location
            if data.location_lat is not None:
                update_data["location_lat"] = data.location_lat
            if data.location_lng is not None:
                update_data["location_lng"] = data.location_lng
            if data.is_online is not None:
                update_data["is_online"] = data.is_online
            if data.online_url:
                update_data["online_url"] = data.online_url
            if data.price is not None:
                update_data["price"] = data.price
            if data.currency:
                update_data["currency"] = data.currency
            if data.capacity is not None:
                update_data["capacity"] = data.capacity
            if data.status:
                update_data["status"] = data.status.value
            if data.is_promoted is not None:
                update_data["is_promoted"] = data.is_promoted
            if data.tags is not None:
                update_data["tags"] = data.tags
            
            response = self.supabase.table("events").update(update_data).eq("id", event_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating event: {e}")
            return None
    
    async def delete_event(self, event_id: str) -> bool:
        """Delete an event"""
        try:
            response = self.supabase.table("events").delete().eq("id", event_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error deleting event: {e}")
            return False
    
    async def get_events(self, filters: EventFilter) -> Dict:
        """Get events with filters"""
        try:
            query = self.supabase.table("events").select("""
                *,
                profiles:organizer_id (
                    id,
                    name,
                    avatar_url
                )
            """, count="exact")
            
            # Apply filters
            if filters.status:
                query = query.eq("status", filters.status.value)
            
            if filters.event_type:
                query = query.eq("event_type", filters.event_type.value)
            
            if filters.is_free is not None:
                if filters.is_free:
                    query = query.eq("price", 0)
                else:
                    query = query.neq("price", 0)
            
            if filters.price_min is not None:
                query = query.gte("price", filters.price_min)
            
            if filters.price_max is not None:
                query = query.lte("price", filters.price_max)
            
            if filters.date_from:
                query = query.gte("date_time", filters.date_from.isoformat())
            
            if filters.date_to:
                query = query.lte("date_time", filters.date_to.isoformat())
            
            if filters.search:
                # Full-text search on title and description
                query = query.or_(f"title.ilike.%{filters.search}%,description.ilike.%{filters.search}%")
            
            if filters.location:
                query = query.ilike("location", f"%{filters.location}%")
            
            # Order by promoted first, then by date
            query = query.order("is_promoted", desc=True).order("date_time", desc=True)
            
            # Pagination
            query = query.range(filters.offset, filters.offset + filters.limit - 1)
            
            response = query.execute()
            
            return {
                "data": response.data,
                "total": response.count,
                "has_more": filters.offset + filters.limit < response.count
            }
        except Exception as e:
            print(f"Error getting events: {e}")
            return {"data": [], "total": 0, "has_more": False}
    
    async def get_trending_events(self, limit: int = 10) -> List[Dict]:
        """Get trending events (most tickets sold)"""
        try:
            response = self.supabase.rpc("get_trending_events", {"p_limit": limit}).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting trending events: {e}")
            return []
    
    async def get_nearby_events(self, lat: float, lng: float, radius_km: float = 10, limit: int = 10) -> List[Dict]:
        """Get events near a location"""
        try:
            response = self.supabase.rpc("get_nearby_events", {
                "p_lat": lat,
                "p_lng": lng,
                "p_radius": radius_km,
                "p_limit": limit
            }).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting nearby events: {e}")
            return []
    
    async def get_organizer_events(self, organizer_id: str, status: Optional[EventStatus] = None) -> List[Dict]:
        """Get all events by an organizer"""
        try:
            query = self.supabase.table("events").select("*").eq("organizer_id", organizer_id)
            
            if status:
                query = query.eq("status", status.value)
            
            query = query.order("date_time", desc=True)
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting organizer events: {e}")
            return []
    
    # ============== TICKET OPERATIONS ==============
    
    async def create_ticket(self, ticket_data: Dict) -> Optional[Dict]:
        """Create a new ticket"""
        try:
            response = self.supabase.table("tickets").insert(ticket_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating ticket: {e}")
            return None
    
    async def get_ticket(self, ticket_id: str) -> Optional[Dict]:
        """Get ticket by ID"""
        try:
            response = self.supabase.table("tickets").select("""
                *,
                events (
                    id,
                    title,
                    date_time,
                    location
                )
            """).eq("id", ticket_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting ticket: {e}")
            return None
    
    async def get_user_tickets(self, user_id: str) -> List[Dict]:
        """Get all tickets for a user"""
        try:
            response = self.supabase.table("tickets").select("""
                *,
                events (
                    id,
                    title,
                    date_time,
                    location,
                    image_url
                )
            """).eq("user_id", user_id).order("created_at", desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting user tickets: {e}")
            return []
    
    async def verify_ticket_qr(self, qr_code: str) -> Optional[Dict]:
        """Verify ticket QR code"""
        try:
            response = self.supabase.table("tickets").select("""
                *,
                events (
                    id,
                    title,
                    date_time,
                    organizer_id
                )
            """).eq("qr_code", qr_code).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error verifying ticket: {e}")
            return None
    
    async def check_in_ticket(self, ticket_id: str) -> bool:
        """Mark ticket as checked in"""
        try:
            response = self.supabase.table("tickets").update({
                "is_checked_in": True,
                "checked_in_at": datetime.utcnow().isoformat()
            }).eq("id", ticket_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error checking in ticket: {e}")
            return False
    
    async def get_event_tickets(self, event_id: str) -> List[Dict]:
        """Get all tickets for an event"""
        try:
            response = self.supabase.table("tickets").select("""
                *,
                profiles:user_id (
                    id,
                    name,
                    email
                )
            """).eq("event_id", event_id).order("created_at", desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting event tickets: {e}")
            return []
    
    # ============== PAYMENT OPERATIONS ==============
    
    async def create_payment(self, payment_data: Dict) -> Optional[Dict]:
        """Create a new payment"""
        try:
            response = self.supabase.table("payments").insert(payment_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating payment: {e}")
            return None
    
    async def get_payment(self, payment_id: str) -> Optional[Dict]:
        """Get payment by ID"""
        try:
            response = self.supabase.table("payments").select("*").eq("id", payment_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting payment: {e}")
            return None
    
    async def update_payment_status(self, payment_id: str, status: PaymentStatus, transaction_id: Optional[str] = None) -> bool:
        """Update payment status"""
        try:
            update_data = {"status": status.value}
            if transaction_id:
                update_data["transaction_id"] = transaction_id
            
            response = self.supabase.table("payments").update(update_data).eq("id", payment_id).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error updating payment: {e}")
            return False
    
    async def get_user_payments(self, user_id: str) -> List[Dict]:
        """Get all payments for a user"""
        try:
            response = self.supabase.table("payments").select("""
                *,
                events (
                    id,
                    title
                )
            """).eq("user_id", user_id).order("created_at", desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting user payments: {e}")
            return []
    
    # ============== SUBSCRIPTION OPERATIONS ==============
    
    async def get_user_subscription(self, user_id: str) -> Optional[Dict]:
        """Get current user subscription"""
        try:
            response = self.supabase.table("subscriptions").select("""
                *
            """).eq("user_id", user_id).eq("status", "active").order("end_date", desc=True).limit(1).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting subscription: {e}")
            return None
    
    async def create_subscription(self, subscription_data: Dict) -> Optional[Dict]:
        """Create a new subscription"""
        try:
            response = self.supabase.table("subscriptions").insert(subscription_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating subscription: {e}")
            return None
    
    # ============== ANALYTICS OPERATIONS ==============
    
    async def get_organizer_analytics(self, organizer_id: str) -> Dict:
        """Get analytics for an organizer"""
        try:
            # Get events stats
            events_response = self.supabase.table("events").select("""
                id,
                status,
                capacity
            """).eq("organizer_id", organizer_id).execute()
            
            events = events_response.data if events_response.data else []
            
            # Get tickets stats
            event_ids = [e["id"] for e in events]
            if event_ids:
                tickets_response = self.supabase.table("tickets").select("""
                    id,
                    event_id,
                    total_price,
                    payment_status
                """).in_("event_id", event_ids).execute()
                tickets = tickets_response.data if tickets_response.data else []
            else:
                tickets = []
            
            total_tickets_sold = len([t for t in tickets if t["payment_status"] == "completed"])
            total_revenue = sum(t["total_price"] for t in tickets if t["payment_status"] == "completed")
            
            return {
                "total_events": len(events),
                "total_tickets_sold": total_tickets_sold,
                "total_revenue": total_revenue,
                "total_attendees": total_tickets_sold,
                "upcoming_events": len([e for e in events if e["status"] == "published"]),
                "completed_events": len([e for e in events if e["status"] == "completed"])
            }
        except Exception as e:
            print(f"Error getting analytics: {e}")
            return {
                "total_events": 0,
                "total_tickets_sold": 0,
                "total_revenue": 0,
                "total_attendees": 0,
                "upcoming_events": 0,
                "completed_events": 0
            }
    
    # ============== SAVED EVENTS (WISHLIST) ==============
    
    async def save_event(self, user_id: str, event_id: str) -> bool:
        """Save an event to user's wishlist"""
        try:
            response = self.supabase.table("saved_events").insert({
                "user_id": user_id,
                "event_id": event_id
            }).execute()
            return len(response.data) > 0
        except Exception as e:
            print(f"Error saving event: {e}")
            return False
    
    async def unsave_event(self, user_id: str, event_id: str) -> bool:
        """Remove event from wishlist"""
        try:
            response = self.supabase.table("saved_events").delete().eq("user_id", user_id).eq("event_id", event_id).execute()
            return len(response.data) >= 0
        except Exception as e:
            print(f"Error unsaving event: {e}")
            return False
    
    async def get_saved_events(self, user_id: str) -> List[Dict]:
        """Get user's saved events"""
        try:
            response = self.supabase.table("saved_events").select("""
                *,
                events (
                    *,
                    profiles:organizer_id (
                        id,
                        name,
                        avatar_url
                    )
                )
            """).eq("user_id", user_id).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting saved events: {e}")
            return []
    
    # ============== REVIEWS & COMMENTS ==============
    
    async def create_review(self, review_data: Dict) -> Optional[Dict]:
        """Create a review for an event"""
        try:
            response = self.supabase.table("reviews").insert(review_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating review: {e}")
            return None
    
    async def get_event_reviews(self, event_id: str) -> List[Dict]:
        """Get all reviews for an event"""
        try:
            response = self.supabase.table("reviews").select("""
                *,
                profiles:user_id (
                    id,
                    name,
                    avatar_url
                )
            """).eq("event_id", event_id).order("created_at", desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting reviews: {e}")
            return []
