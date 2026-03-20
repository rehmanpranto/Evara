"""
API routes for payments
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import Client
from typing import Optional
from datetime import datetime
import uuid

from app.models.schemas import (
    PaymentMethod, PaymentStatus, PaymentResponse,
    bKashPaymentRequest, NagadPaymentRequest, MessageResponse
)
from app.core.security import get_supabase_client, get_current_user
from app.services.supabase_service import SupabaseService
from app.services.payment_service import payment_service
from app.services.ticket_service import ticket_service

router = APIRouter(prefix="/payments", tags=["Payments"])
security = HTTPBearer(auto_error=False)


def get_supabase_service(supabase: Client = Depends(get_supabase_client)) -> SupabaseService:
    """Get Supabase service instance"""
    return SupabaseService(supabase)


@router.post("/create")
async def create_payment(
    payment_method: PaymentMethod,
    amount: float,
    ticket_id: str,
    event_id: str,
    phone_number: Optional[str] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Create a payment for ticket purchase"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Generate invoice ID
        invoice_id = f"INV{uuid.uuid4().hex[:12].upper()}"
        
        # Calculate commission
        commission, net_amount = ticket_service.calculate_commission(amount, user.get("role", "user"))
        
        # Create payment record
        payment_id = f"PAY{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        payment_record = {
            "id": payment_id,
            "user_id": user_id,
            "amount": amount,
            "commission": commission,
            "net_amount": net_amount,
            "payment_method": payment_method.value,
            "status": "pending",
            "event_id": event_id,
            "ticket_id": ticket_id,
            "invoice_id": invoice_id
        }
        
        payment = await service.create_payment(payment_record)
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create payment"
            )
        
        # Create payment with gateway
        callback_url = f"http://localhost:8000/api/v1/payments/callback/{payment_method.value}/{payment_id}"
        
        gateway_response = await payment_service.create_payment(
            method=payment_method,
            amount=amount,
            invoice_id=invoice_id,
            callback_url=callback_url,
            phone_number=phone_number or ""
        )
        
        if not gateway_response:
            # Update payment status to failed
            await service.update_payment_status(payment_id, PaymentStatus.FAILED)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to initialize payment gateway"
            )
        
        return {
            "payment_id": payment_id,
            "gateway_response": gateway_response,
            "amount": amount,
            "payment_method": payment_method.value
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/callback/{payment_method}/{payment_id}")
async def payment_callback(
    payment_method: PaymentMethod,
    payment_id: str,
    paymentID: Optional[str] = None,
    status: Optional[str] = None,
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Payment gateway callback"""
    try:
        # Get payment record
        payment = await service.get_payment(payment_id)
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        # Query payment status from gateway
        gateway_status = await payment_service.query_payment(payment_method, payment_id)
        
        if gateway_status and gateway_status.get("status") in ["Completed", "Success", "completed"]:
            # Update payment status
            await service.update_payment_status(
                payment_id,
                PaymentStatus.COMPLETED,
                gateway_status.get("trx_id") or payment_id
            )
            
            # Update ticket status
            if payment.get("ticket_id"):
                supabase.table("tickets").update({
                    "payment_status": "completed"
                }).eq("id", payment["ticket_id"]).execute()
                
                # Update event tickets sold
                if payment.get("event_id"):
                    event = await service.get_event(payment["event_id"])
                    if event:
                        supabase.table("events").update({
                            "tickets_sold": event.get("tickets_sold", 0) + 1
                        }).eq("id", payment["event_id"]).execute()
            
            return {"status": "success", "message": "Payment completed successfully"}
        else:
            # Update payment status to failed
            await service.update_payment_status(payment_id, PaymentStatus.FAILED)
            return {"status": "failed", "message": "Payment failed"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get payment by ID"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        payment = await service.get_payment(payment_id)
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        # Check if user owns the payment or is admin
        if payment["user_id"] != user_id and user.get("role") != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have access to this payment"
            )
        
        return PaymentResponse(**payment)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/user/my-payments", response_model=list)
async def get_my_payments(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get all payments for current user"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        payments = await service.get_user_payments(user_id)
        return [PaymentResponse(**payment) for payment in payments if payment]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{payment_id}/refund")
async def refund_payment(
    payment_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Refund a payment (admin only)"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Check if user is admin
        profile = await service.get_user_profile(user_id)
        if not profile or profile.get("role") != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can process refunds"
            )
        
        # Get payment
        payment = await service.get_payment(payment_id)
        
        if not payment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Payment not found"
            )
        
        if payment["status"] != "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only completed payments can be refunded"
            )
        
        # Process refund based on payment method
        payment_method = PaymentMethod(payment["payment_method"])
        refund_response = None
        
        if payment_method == PaymentMethod.BKASH:
            refund_id = f"REF{uuid.uuid4().hex[:12].upper()}"
            refund_response = await payment_service.bkash_refund(
                payment_id,
                payment["amount"],
                refund_id
            )
        
        if refund_response and refund_response.get("success"):
            # Update payment status
            await service.update_payment_status(payment_id, PaymentStatus.REFUNDED)
            
            # Update ticket status
            if payment.get("ticket_id"):
                supabase.table("tickets").update({
                    "payment_status": "refunded"
                }).eq("id", payment["ticket_id"]).execute()
            
            return {"message": "Refund processed successfully", "refund_id": refund_id}
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to process refund"
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
