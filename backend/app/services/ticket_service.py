"""
Ticket service for QR code generation and validation
"""
import qrcode
import io
import base64
import uuid
from typing import Optional
from datetime import datetime
from app.core.config import settings


class TicketService:
    """Service for ticket-related operations"""
    
    @staticmethod
    def generate_qr_code(ticket_id: str, user_id: str, event_id: str) -> str:
        """Generate QR code for a ticket"""
        # Create unique QR data
        qr_data = f"EVARA|{ticket_id}|{user_id}|{event_id}|{datetime.utcnow().timestamp()}"
        
        # Generate QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Convert to base64 for storage
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.read()).decode()
        
        # Return unique ticket code (stored in DB)
        ticket_code = f"EVT{uuid.uuid4().hex[:12].upper()}"
        return ticket_code
    
    @staticmethod
    def generate_qr_image(ticket_code: str) -> bytes:
        """Generate QR code image for a ticket"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(ticket_code)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()
    
    @staticmethod
    def validate_qr_format(qr_code: str) -> bool:
        """Validate QR code format"""
        # Basic validation - QR code should be non-empty string
        return bool(qr_code and len(qr_code) > 5)
    
    @staticmethod
    def calculate_ticket_price(
        event_price: float,
        ticket_type: str,
        quantity: int
    ) -> float:
        """Calculate total ticket price based on type and quantity"""
        base_price = event_price
        
        # Apply ticket type multipliers
        if ticket_type == "VIP":
            base_price *= 2.0  # VIP is 2x standard
        elif ticket_type == "Free":
            base_price = 0
        
        return base_price * quantity
    
    @staticmethod
    def calculate_commission(amount: float, user_role: str = "user") -> tuple:
        """Calculate platform commission"""
        if user_role == "premium":
            commission_rate = settings.PREMIUM_COMMISSION_PERCENT
        elif user_role == "organizer":  # Pro organizers
            commission_rate = settings.PRO_COMMISSION_PERCENT
        else:
            commission_rate = settings.DEFAULT_COMMISSION_PERCENT
        
        commission = amount * (commission_rate / 100)
        net_amount = amount - commission
        
        return commission, net_amount


# Singleton instance
ticket_service = TicketService()
