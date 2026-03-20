"""
API routes for events
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import Client
from typing import List, Optional
import uuid
import io
from PIL import Image

from app.models.schemas import (
    EventCreate, EventUpdate, EventResponse, EventFilter,
    EventStatus, EventType, MessageResponse, PaginatedResponse
)
from app.core.security import get_supabase_client, get_current_user
from app.services.supabase_service import SupabaseService
from app.core.config import settings

router = APIRouter(prefix="/events", tags=["Events"])
security = HTTPBearer(auto_error=False)


def get_supabase_service(supabase: Client = Depends(get_supabase_client)) -> SupabaseService:
    """Get Supabase service instance"""
    return SupabaseService(supabase)


async def upload_image(file: UploadFile, event_id: str) -> Optional[str]:
    """Upload event image to Supabase storage"""
    try:
        # Validate file type
        if not file.content_type or file.content_type not in settings.ALLOWED_IMAGE_TYPES.split(","):
            return None
        
        # Validate file size
        contents = await file.read()
        if len(contents) > settings.MAX_UPLOAD_SIZE:
            return None
        
        # Process image
        img = Image.open(io.BytesIO(contents))
        img.thumbnail((1200, 800))  # Resize for optimization
        
        # Save processed image
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        buffer.seek(0)
        
        # Upload to Supabase storage
        supabase = get_supabase_client()
        file_extension = file.filename.split(".")[-1] if "." in file.filename else "jpg"
        file_path = f"events/{event_id}/cover.{file_extension}"
        
        response = supabase.storage.from_(settings.STORAGE_BUCKET_NAME).upload(
            file_path,
            buffer.getvalue(),
            {"content-type": "image/jpeg"}
        )
        
        # Get public URL
        public_url = supabase.storage.from_(settings.STORAGE_BUCKET_NAME).get_public_url(file_path)
        return public_url
    except Exception as e:
        print(f"Error uploading image: {e}")
        return None


@router.post("/", response_model=EventResponse)
async def create_event(
    title: str = Form(...),
    description: str = Form(...),
    event_type: EventType = Form(...),
    date_time: str = Form(...),
    location: str = Form(...),
    price: float = Form(default=0),
    capacity: int = Form(default=100),
    file: Optional[UploadFile] = File(None),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Create a new event"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Check if user is organizer
        profile = await service.get_user_profile(user_id)
        if not profile or profile.get("role") not in ["organizer", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only organizers can create events"
            )
        
        # Parse datetime
        from datetime import datetime
        try:
            event_datetime = datetime.fromisoformat(date_time.replace("Z", "+00:00"))
        except:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date_time format. Use ISO 8601 format."
            )
        
        # Create event data
        event_data = EventCreate(
            title=title,
            description=description,
            event_type=event_type,
            date_time=event_datetime,
            location=location,
            price=price,
            capacity=capacity,
            status=EventStatus.DRAFT
        )
        
        # Create event in database
        event = await service.create_event(event_data, user_id)
        
        if not event:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create event"
            )
        
        # Upload image if provided
        image_url = None
        if file:
            image_url = await upload_image(file, event["id"])
            if image_url:
                await service.update_event(event["id"], EventUpdate())
                supabase.table("events").update({"image_url": image_url}).eq("id", event["id"]).execute()
        
        # Get full event data
        full_event = await service.get_event(event["id"])
        
        return EventResponse(**full_event)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/", response_model=PaginatedResponse)
async def get_events(
    event_type: Optional[EventType] = None,
    is_free: Optional[bool] = None,
    price_min: Optional[float] = None,
    price_max: Optional[float] = None,
    search: Optional[str] = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get all events with filters"""
    try:
        filters = EventFilter(
            event_type=event_type,
            is_free=is_free,
            price_min=price_min,
            price_max=price_max,
            search=search,
            limit=limit,
            offset=offset
        )
        
        result = await service.get_events(filters)
        
        # Convert to EventResponse objects
        events_data = []
        for event in result["data"]:
            try:
                event_response = EventResponse(**event)
                events_data.append(event_response)
            except Exception as e:
                print(f"Error converting event: {e}")
                continue
        
        return PaginatedResponse(
            data=events_data,
            total=result["total"],
            page=(offset // limit) + 1,
            limit=limit,
            has_more=result["has_more"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/trending", response_model=List[EventResponse])
async def get_trending_events(
    limit: int = Query(default=10, ge=1, le=50),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get trending events"""
    try:
        events = await service.get_trending_events(limit)
        return [EventResponse(**event) for event in events if event]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/nearby", response_model=List[EventResponse])
async def get_nearby_events(
    lat: float = Query(..., description="Latitude"),
    lng: float = Query(..., description="Longitude"),
    radius: float = Query(default=10, ge=1, le=100),
    limit: int = Query(default=10, ge=1, le=50),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get events near a location"""
    try:
        events = await service.get_nearby_events(lat, lng, radius, limit)
        return [EventResponse(**event) for event in events if event]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: str,
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get event by ID"""
    try:
        event = await service.get_event(event_id)
        
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        return EventResponse(**event)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: str,
    event_data: EventUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Update an event"""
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
        
        # Check if user is the organizer
        if event["organizer_id"] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own events"
            )
        
        # Update event
        updated_event = await service.update_event(event_id, event_data)
        
        if not updated_event:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update event"
            )
        
        return EventResponse(**updated_event)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{event_id}")
async def delete_event(
    event_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Delete an event"""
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
        
        # Check if user is the organizer or admin
        if event["organizer_id"] != user_id and user.get("role") != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own events"
            )
        
        # Delete event
        success = await service.delete_event(event_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to delete event"
            )
        
        return {"message": "Event deleted successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/organizer/my-events", response_model=List[EventResponse])
async def get_my_events(
    status_filter: Optional[EventStatus] = None,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Get all events created by current user"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        events = await service.get_organizer_events(user_id, status_filter)
        return [EventResponse(**event) for event in events if event]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{event_id}/save")
async def save_event(
    event_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Save event to wishlist"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        # Check if event exists
        event = await service.get_event(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        success = await service.save_event(user_id, event_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to save event"
            )
        
        return {"message": "Event saved successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{event_id}/save")
async def unsave_event(
    event_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client),
    service: SupabaseService = Depends(get_supabase_service)
):
    """Remove event from wishlist"""
    try:
        # Get current user
        user = await get_current_user(credentials, supabase)
        user_id = user["id"]
        
        success = await service.unsave_event(user_id, event_id)
        
        return {"message": "Event removed from wishlist"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
