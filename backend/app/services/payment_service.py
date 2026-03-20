"""
Payment service for handling bKash, Nagad, and Rocket integrations
"""
import httpx
import uuid
from typing import Optional, Dict
from app.core.config import settings
from app.models.schemas import PaymentMethod


class PaymentService:
    """Service for handling payment gateway integrations"""
    
    def __init__(self):
        self.bkash_base = settings.BKASH_BASE_URL
        self.nagad_base = settings.NAGAD_BASE_URL
        self.rocket_base = settings.ROCKET_BASE_URL
    
    # ============== BKASH INTEGRATION ==============
    
    async def bkash_grant_token(self) -> Optional[str]:
        """Get bKash API token"""
        try:
            headers = {
                "username": settings.BKASH_USERNAME,
                "password": settings.BKASH_PASSWORD,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.bkash_base}/tokenized/checkout/token/grant",
                    headers=headers,
                    json={}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("id_token")
                else:
                    print(f"bKash token error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"bKash token exception: {e}")
            return None
    
    async def bkash_create_payment(
        self,
        amount: float,
        invoice_id: str,
        callback_url: str
    ) -> Optional[Dict]:
        """Create bKash payment"""
        try:
            id_token = await self.bkash_grant_token()
            if not id_token:
                return None
            
            headers = {
                "Authorization": f"Bearer {id_token}",
                "X-App-Key": settings.BKASH_APP_KEY,
                "Content-Type": "application/json"
            }
            
            payload = {
                "mode": "0011",
                "payerReference": "",
                "callbackURL": callback_url,
                "amount": str(amount),
                "currency": "BDT",
                "intent": "sale",
                "merchantInvoiceNumber": invoice_id
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.bkash_base}/tokenized/checkout/create",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("paymentID"),
                        "bkash_url": data.get("bkashURL"),
                        "amount": data.get("amount"),
                        "status": data.get("status"),
                        "invoice_id": invoice_id
                    }
                else:
                    print(f"bKash create payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"bKash create payment exception: {e}")
            return None
    
    async def bkash_execute_payment(self, payment_id: str) -> Optional[Dict]:
        """Execute bKash payment (after user authorization)"""
        try:
            id_token = await self.bkash_grant_token()
            if not id_token:
                return None
            
            headers = {
                "Authorization": f"Bearer {id_token}",
                "X-App-Key": settings.BKASH_APP_KEY,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.bkash_base}/tokenized/checkout/execute/{payment_id}",
                    headers=headers,
                    json={}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("paymentID"),
                        "trx_id": data.get("trxID"),
                        "amount": data.get("amount"),
                        "status": data.get("status"),
                        "success": data.get("status") == "Completed"
                    }
                else:
                    print(f"bKash execute payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"bKash execute payment exception: {e}")
            return None
    
    async def bkash_query_payment(self, payment_id: str) -> Optional[Dict]:
        """Query bKash payment status"""
        try:
            id_token = await self.bkash_grant_token()
            if not id_token:
                return None
            
            headers = {
                "Authorization": f"Bearer {id_token}",
                "X-App-Key": settings.BKASH_APP_KEY,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.bkash_base}/tokenized/checkout/query/{payment_id}",
                    headers=headers,
                    json={}
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("paymentID"),
                        "trx_id": data.get("trxID"),
                        "amount": data.get("amount"),
                        "status": data.get("status")
                    }
                else:
                    print(f"bKash query payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"bKash query payment exception: {e}")
            return None
    
    async def bkash_refund(self, payment_id: str, amount: float, refund_id: str) -> Optional[Dict]:
        """Refund bKash payment"""
        try:
            id_token = await self.bkash_grant_token()
            if not id_token:
                return None
            
            headers = {
                "Authorization": f"Bearer {id_token}",
                "X-App-Key": settings.BKASH_APP_KEY,
                "Content-Type": "application/json"
            }
            
            payload = {
                "paymentID": payment_id,
                "refundAmount": str(amount),
                "trxID": "",
                "sku": "",
                "reason": "Refund"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.bkash_base}/tokenized/checkout/refund",
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "refund_id": data.get("refundTrxID"),
                        "status": data.get("status"),
                        "success": data.get("status") == "Completed"
                    }
                else:
                    print(f"bKash refund error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"bKash refund exception: {e}")
            return None
    
    # ============== NAGAD INTEGRATION ==============
    
    async def nagad_create_payment(
        self,
        amount: float,
        invoice_id: str,
        phone_number: str
    ) -> Optional[Dict]:
        """Create Nagad payment (Push Payment)"""
        try:
            # Generate a unique reference
            reference = f"NAG{uuid.uuid4().hex[:12].upper()}"
            
            # Nagad uses a specific hash generation
            # In production, implement proper hash according to Nagad docs
            hash_key = f"{settings.NAGAD_MERCHANT_ID}{reference}{amount}{settings.NAGAD_API_KEY}"
            
            payload = {
                "merchantId": settings.NAGAD_MERCHANT_ID,
                "datetime": str(int(uuid.uuid1())),
                "orderId": invoice_id,
                "challenge": reference,
                "amount": str(amount),
                "phoneNumber": phone_number,
                "hash": hash_key  # In production, use proper SHA256 hash
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.nagad_base}/v1/payments",
                    json=payload,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code in [200, 201]:
                    data = response.json()
                    return {
                        "payment_id": data.get("orderId"),
                        "reference": reference,
                        "amount": str(amount),
                        "status": data.get("status", "pending"),
                        "invoice_id": invoice_id
                    }
                else:
                    print(f"Nagad create payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Nagad create payment exception: {e}")
            return None
    
    async def nagad_query_payment(self, invoice_id: str) -> Optional[Dict]:
        """Query Nagad payment status"""
        try:
            reference = f"NAG{uuid.uuid4().hex[:12].upper()}"
            hash_key = f"{settings.NAGAD_MERCHANT_ID}{invoice_id}{settings.NAGAD_API_KEY}"
            
            headers = {
                "merchantId": settings.NAGAD_MERCHANT_ID,
                "datetime": str(int(uuid.uuid1())),
                "challenge": reference,
                "hash": hash_key
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.nagad_base}/v1/payments/{invoice_id}",
                    headers=headers
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("orderId"),
                        "trx_id": data.get("trxId"),
                        "amount": data.get("amount"),
                        "status": data.get("status")
                    }
                else:
                    print(f"Nagad query payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Nagad query payment exception: {e}")
            return None
    
    # ============== ROCKET INTEGRATION ==============
    # Note: Rocket API implementation is similar to bKash/Nagad
    # Adjust according to actual Rocket API documentation
    
    async def rocket_create_payment(
        self,
        amount: float,
        invoice_id: str,
        callback_url: str
    ) -> Optional[Dict]:
        """Create Rocket payment"""
        try:
            # This is a placeholder - implement according to Rocket's actual API
            payload = {
                "merchant_id": settings.ROCKET_MERCHANT_ID,
                "amount": str(amount),
                "invoice_id": invoice_id,
                "callback_url": callback_url,
                "currency": "BDT"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.rocket_base}/api/v1/payments",
                    json=payload,
                    headers={
                        "Authorization": f"Bearer {settings.ROCKET_API_KEY}",
                        "Content-Type": "application/json"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("payment_id"),
                        "rocket_url": data.get("payment_url"),
                        "amount": str(amount),
                        "status": "pending",
                        "invoice_id": invoice_id
                    }
                else:
                    print(f"Rocket create payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Rocket create payment exception: {e}")
            return None
    
    async def rocket_query_payment(self, payment_id: str) -> Optional[Dict]:
        """Query Rocket payment status"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.rocket_base}/api/v1/payments/{payment_id}",
                    headers={
                        "Authorization": f"Bearer {settings.ROCKET_API_KEY}"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return {
                        "payment_id": data.get("payment_id"),
                        "trx_id": data.get("trx_id"),
                        "amount": data.get("amount"),
                        "status": data.get("status")
                    }
                else:
                    print(f"Rocket query payment error: {response.status_code} - {response.text}")
                    return None
        except Exception as e:
            print(f"Rocket query payment exception: {e}")
            return None
    
    # ============== PAYMENT FACTORY ==============
    
    async def create_payment(
        self,
        method: PaymentMethod,
        amount: float,
        invoice_id: str,
        callback_url: str = "",
        phone_number: str = ""
    ) -> Optional[Dict]:
        """Factory method to create payment based on method"""
        
        if method == PaymentMethod.BKASH:
            return await self.bkash_create_payment(amount, invoice_id, callback_url)
        elif method == PaymentMethod.NAGAD:
            return await self.nagad_create_payment(amount, invoice_id, phone_number)
        elif method == PaymentMethod.ROCKET:
            return await self.rocket_create_payment(amount, invoice_id, callback_url)
        else:
            print(f"Unknown payment method: {method}")
            return None
    
    async def query_payment(
        self,
        method: PaymentMethod,
        payment_id: str
    ) -> Optional[Dict]:
        """Factory method to query payment based on method"""
        
        if method == PaymentMethod.BKASH:
            return await self.bkash_query_payment(payment_id)
        elif method == PaymentMethod.NAGAD:
            return await self.nagad_query_payment(payment_id)
        elif method == PaymentMethod.ROCKET:
            return await self.rocket_query_payment(payment_id)
        else:
            print(f"Unknown payment method: {method}")
            return None


# Singleton instance
payment_service = PaymentService()
