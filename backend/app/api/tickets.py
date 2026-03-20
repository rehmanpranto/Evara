"""
API routes for tickets
"""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import Client
from typing import List
from datetime import datetime
import io

from app.models.schemas import (
    TicketPurchase, TicketResponse, PaymentMethod, PaymentStatus,
    TicketType, MessageResponse
)
from app.core.security import get_supabase_client, get_current_user
from app.services.supabase_service import SupabaseService
from app.services.ticket_service import ticket_service
from app.services.payment_service import payment_service
from app.core.config import settings

router = APIRouter(prefix="/tickets", tags=["Tickets"])
security = HTTPBearer(auto_error=False)


def get_supabase_service(supabase: Client = Depends(get_supabase_client)) -> SupabaseService:
    """Get Supabase service instance"""
    return SupabaseService(supabase)


@router.post("/purchase", response_model=TicketResponse)
async def purchase_ticket(
    ticket_data: TicketPurchase,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Purchase a ticket for an event"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Get event
        event = await service.get_event(ticket_data.event_id)
        
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Check if event is published
        if event["status"] != "published":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Event is not available for ticket purchase"
            )
        
        # Check capacity
        if event["tickets_sold"] + ticket_data.quantity > event["capacity"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Not enough tickets available"
            )
        
        # Calculate total price
        total_price = ticket_service.calculate_ticket_price(
            event["price"],
            ticket_data.ticket_type.value,
            ticket_data.quantity
        )
        
        # Generate QR code
        ticket_id = f"TKT{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        qr_code = ticket_service.generate_qr_code(ticket_id, user_id, ticket_data.event_id)
        
        # Create ticket (pending payment)
        ticket_record = {
            "id": ticket_id,
            "event_id": ticket_data.event_id,
            "user_id": user_id,
            "ticket_type": ticket_data.ticket_type.value,
            "quantity": ticket_data.quantity,
            "total_price": total_price,
            "payment_status": "pending",
            "payment_method": ticket_data.payment_method.value,
            "qr_code": qr_code,
            "attendee_name": ticket_data.attendee_name,
            "attendee_email": ticket_data.attendee_email,
            "attendee_phone": ticket_data.attendee_phone
        }
        
        ticket = await service.create_ticket(ticket_record)
        
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create ticket"
            )
        
        # If free event, mark as completed
        if total_price == 0:
            await service.update_payment_status(ticket_id, PaymentStatus.COMPLETED)
            # Update event tickets sold
            supabase.table("events").update({
                "tickets_sold": event["tickets_sold"] + ticket_data.quantity
            }).eq("id", ticket_data.event_id).execute()
        else:
            # Create payment record
            commission, net_amount = ticket_service.calculate_commission(total_price, user.get("role", "user"))
            
            payment_record = {
                "id": f"PAY{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                "user_id": user_id,
                "amount": total_price,
                "commission": commission,
                "net_amount": net_amount,
                "payment_method": ticket_data.payment_method.value,
                "status": "pending",
                "event_id": ticket_data.event_id,
                "ticket_id": ticket_id
            }
            
            await service.create_payment(payment_record)
        
        return TicketResponse(**ticket)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/my-tickets", response_model=List[TicketResponse])
async def get_my_tickets(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get all tickets for current user"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        tickets = await service.get_user_tickets(user_id)
        return [TicketResponse(**ticket) for ticket in tickets if ticket]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(
    ticket_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get ticket by ID"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        ticket = await service.get_ticket(ticket_id)
        
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
        # Check if user owns the ticket or is event organizer
        if ticket["user_id"] != user_id and user.get("role") != "admin":
            # Check if user is organizer
            event = await service.get_event(ticket["event_id"])
            if event and event["organizer_id"] != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have access to this ticket"
                )
        
        return TicketResponse(**ticket)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{ticket_id}/qr")
async def get_ticket_qr(
    ticket_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get QR code image for a ticket"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        ticket = await service.get_ticket(ticket_id)
        
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
        # Check if user owns the ticket
        if ticket["user_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this ticket"
            )
        
        # Generate QR image
        qr_image = ticket_service.generate_qr_image(ticket["qr_code"])
        
        return Response(
            content=qr_image,
            media_type="image/png"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{ticket_id}/check-in")
async def check_in_ticket(
    ticket_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Check in a ticket (for organizers)"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        ticket = await service.get_ticket(ticket_id)
        
        if not ticket:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ticket not found"
            )
        
        # Check if user is event organizer
        event = await service.get_event(ticket["event_id"])
        if not event or event["organizer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only event organizers can check in tickets"
            )
        
        # Check if already checked in
        if ticket.get("is_checked_in"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ticket already checked in"
            )
        
        # Check in ticket
        success = await service.check_in_ticket(ticket_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to check in ticket"
            )
        
        return {"message": "Ticket checked in successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify-qr")
async def verify_ticket_qr(
    qr_code: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Verify ticket QR code"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        ticket = await service.verify_ticket_qr(qr_code)
        
        if not ticket:
            return {
                "valid": False,
                "message": "Invalid ticket QR code"
            }
        
        # Check if user is event organizer
        event = ticket.get("events")
        if not event or event.get("organizer_id") != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only event organizers can verify tickets"
            )
        
        return {
            "valid": True,
            "ticket": {
                "id": ticket["id"],
                "event_title": event["title"],
                "attendee_name": ticket.get("attendee_name"),
                "attendee_email": ticket.get("attendee_email"),
                "ticket_type": ticket["ticket_type"],
                "is_checked_in": ticket.get("is_checked_in", False)
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/event/{event_id}", response_model=List[TicketResponse])
async def get_event_tickets(
    event_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get all tickets for an event (for organizers)"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Get event
        event = await service.get_event(event_id)
        
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Check if user is organizer
        if event["organizer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only event organizers can view tickets"
            )
        
        tickets = await service.get_event_tickets(event_id)
        return [TicketResponse(**ticket) for ticket in tickets if ticket]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
