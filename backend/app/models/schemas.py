"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ============== ENUMS ==============

class UserRole(str, Enum):
    USER = "user"
    ORGANIZER = "organizer"
    ADMIN = "admin"


class EventType(str, Enum):
    MUSIC = "Music"
    TECH = "Tech"
    BUSINESS = "Business"
    SPORTS = "Sports"
    EDUCATION = "Education"
    ART = "Art"
    FOOD = "Food"
    NETWORKING = "Networking"
    OTHER = "Other"


class TicketType(str, Enum):
    FREE = "Free"
    STANDARD = "Standard"
    VIP = "VIP"


class PaymentMethod(str, Enum):
    BKASH = "bKash"
    NAGAD = "Nagad"
    ROCKET = "Rocket"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class EventStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


# ============== USER MODELS ==============

class UserCreate(BaseModel):
    """User registration model"""
    email: EmailStr
    password: str = Field(..., min_length=8)
    name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = None
    role: UserRole = UserRole.USER


class UserLogin(BaseModel):
    """User login model"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response model"""
    id: str
    email: str
    name: str
    phone: Optional[str] = None
    role: UserRole
    avatar_url: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    """User profile update model"""
    name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None


# ============== EVENT MODELS ==============

class EventCreate(BaseModel):
    """Event creation model"""
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    event_type: EventType
    date_time: datetime
    end_datetime: Optional[datetime] = None
    location: str = Field(..., max_length=500)
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    is_online: bool = False
    online_url: Optional[str] = None
    price: float = Field(default=0, ge=0)
    currency: str = "BDT"
    capacity: int = Field(default=100, ge=1)
    status: EventStatus = EventStatus.DRAFT
    is_promoted: bool = False
    tags: Optional[List[str]] = None


class EventUpdate(BaseModel):
    """Event update model"""
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[EventType] = None
    date_time: Optional[datetime] = None
    end_datetime: Optional[datetime] = None
    location: Optional[str] = None
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    is_online: Optional[bool] = None
    online_url: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None
    capacity: Optional[int] = None
    status: Optional[EventStatus] = None
    is_promoted: Optional[bool] = None
    tags: Optional[List[str]] = None


class EventResponse(BaseModel):
    """Event response model"""
    id: str
    title: str
    description: str
    event_type: EventType
    date_time: datetime
    end_datetime: Optional[datetime] = None
    location: str
    location_lat: Optional[float] = None
    location_lng: Optional[float] = None
    is_online: bool
    online_url: Optional[str] = None
    price: float
    currency: str
    capacity: int
    tickets_sold: int = 0
    status: EventStatus
    is_promoted: bool
    image_url: Optional[str] = None
    tags: Optional[List[str]] = None
    organizer_id: str
    organizer_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class EventFilter(BaseModel):
    """Event filter model"""
    event_type: Optional[EventType] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    is_free: Optional[bool] = None
    location: Optional[str] = None
    status: Optional[EventStatus] = EventStatus.PUBLISHED
    search: Optional[str] = None
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


# ============== TICKET MODELS ==============

class TicketPurchase(BaseModel):
    """Ticket purchase model"""
    event_id: str
    ticket_type: TicketType = TicketType.STANDARD
    quantity: int = Field(default=1, ge=1, le=10)
    payment_method: PaymentMethod
    attendee_name: str
    attendee_email: EmailStr
    attendee_phone: str


class TicketResponse(BaseModel):
    """Ticket response model"""
    id: str
    event_id: str
    event_title: str
    user_id: str
    ticket_type: TicketType
    quantity: int
    total_price: float
    payment_status: PaymentStatus
    payment_method: Optional[PaymentMethod] = None
    qr_code: str
    is_checked_in: bool = False
    checked_in_at: Optional[datetime] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class TicketQRVerify(BaseModel):
    """Ticket QR verification model"""
    qr_code: str


# ============== PAYMENT MODELS ==============

class PaymentCreate(BaseModel):
    """Payment creation model"""
    amount: float = Field(..., gt=0)
    payment_method: PaymentMethod
    transaction_id: Optional[str] = None
    event_id: Optional[str] = None
    ticket_id: Optional[str] = None


class PaymentResponse(BaseModel):
    """Payment response model"""
    id: str
    user_id: str
    amount: float
    commission: float
    net_amount: float
    payment_method: PaymentMethod
    transaction_id: Optional[str] = None
    status: PaymentStatus
    event_id: Optional[str] = None
    ticket_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class bKashPaymentRequest(BaseModel):
    """bKash payment request"""
    amount: str
    invoice_id: str
    callback_url: str


class bKashPaymentResponse(BaseModel):
    """bKash payment response"""
    paymentID: Optional[str] = None
    trxID: Optional[str] = None
    amount: Optional[str] = None
    status: Optional[str] = None
    msg: Optional[str] = None


class NagadPaymentRequest(BaseModel):
    """Nagad payment request"""
    amount: str
    invoice_id: str
    phone_number: str


# ============== SUBSCRIPTION MODELS ==============

class SubscriptionPlan(str, Enum):
    FREE = "free"
    PRO = "pro"
    PREMIUM = "premium"


class SubscriptionCreate(BaseModel):
    """Subscription creation model"""
    plan: SubscriptionPlan
    payment_method: PaymentMethod


class SubscriptionResponse(BaseModel):
    """Subscription response model"""
    id: str
    user_id: str
    plan: SubscriptionPlan
    status: str
    start_date: datetime
    end_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============== ANALYTICS MODELS ==============

class OrganizerAnalytics(BaseModel):
    """Organizer analytics model"""
    total_events: int = 0
    total_tickets_sold: int = 0
    total_revenue: float = 0
    total_attendees: int = 0
    upcoming_events: int = 0
    completed_events: int = 0


class EventAnalytics(BaseModel):
    """Event analytics model"""
    event_id: str
    total_tickets: int = 0
    tickets_sold: int = 0
    tickets_available: int = 0
    total_revenue: float = 0
    views: int = 0
    saves: int = 0


# ============== GENERIC RESPONSES ==============

class MessageResponse(BaseModel):
    """Generic message response"""
    message: str
    success: bool = True


class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    data: List
    total: int
    page: int
    limit: int
    has_more: bool
