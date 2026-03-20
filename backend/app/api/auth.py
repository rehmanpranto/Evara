"""
API routes for authentication
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import Client
from app.models.schemas import UserCreate, UserLogin, UserResponse, MessageResponse, UserProfileUpdate
from app.core.security import get_supabase_client
from typing import Optional

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer(auto_error=False)


@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, supabase: Client = Depends(get_supabase_client)):
    """Register a new user"""
    try:
        # Create user in Supabase Auth
        auth_response = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create user"
            )
        
        # Create user profile
        profile_data = {
            "id": auth_response.user.id,
            "name": user_data.name,
            "email": user_data.email,
            "phone": user_data.phone,
            "role": user_data.role.value
        }
        
        supabase.table("profiles").insert(profile_data).execute()
        
        return UserResponse(
            id=auth_response.user.id,
            email=auth_response.user.email,
            name=user_data.name,
            phone=user_data.phone,
            role=user_data.role,
            created_at=auth_response.user.created_at
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login")
async def login(credentials: UserLogin, supabase: Client = Depends(get_supabase_client)):
    """Login user"""
    try:
        auth_response = supabase.auth.sign_in_with_password({
            "email": credentials.email,
            "password": credentials.password
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Get user profile
        profile_response = supabase.table("profiles").select("*").eq("id", auth_response.user.id).execute()
        profile = profile_response.data[0] if profile_response.data else None
        
        return {
            "user": {
                "id": auth_response.user.id,
                "email": auth_response.user.email,
                "name": profile.get("name") if profile else auth_response.user.email,
                "phone": profile.get("phone") if profile else None,
                "role": profile.get("role", "user") if profile else "user",
                "avatar_url": profile.get("avatar_url") if profile else None
            },
            "access_token": auth_response.session.access_token if auth_response.session else None,
            "refresh_token": auth_response.session.refresh_token if auth_response.session else None,
            "expires_in": auth_response.session.expires_in if auth_response.session else None
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client)
):
    """Logout user"""
    try:
        if credentials:
            supabase.auth.admin.set_user_role(credentials.credentials, "user")
        
        return {"message": "Logged out successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client)
):
    """Get current user profile"""
    try:
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        # Get user from Supabase
        user_response = supabase.auth.get_user(credentials.credentials)
        
        if not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Get profile
        profile_response = supabase.table("profiles").select("*").eq("id", user_response.user.id).execute()
        profile = profile_response.data[0] if profile_response.data else None
        
        if not profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Profile not found"
            )
        
        return UserResponse(
            id=profile["id"],
            email=profile["email"],
            name=profile["name"],
            phone=profile.get("phone"),
            role=profile.get("role", "user"),
            avatar_url=profile.get("avatar_url"),
            created_at=profile.get("created_at")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.put("/profile", response_model=UserResponse)
async def update_profile(
    profile_data: UserProfileUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client)
):
    """Update user profile"""
    try:
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        # Get user from Supabase
        user_response = supabase.auth.get_user(credentials.credentials)
        
        if not user_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        # Update profile
        update_data = {}
        if profile_data.name:
            update_data["name"] = profile_data.name
        if profile_data.phone:
            update_data["phone"] = profile_data.phone
        if profile_data.avatar_url:
            update_data["avatar_url"] = profile_data.avatar_url
        if profile_data.bio:
            update_data["bio"] = profile_data.bio
        
        profile_response = supabase.table("profiles").update(update_data).eq("id", user_response.user.id).execute()
        
        if not profile_response.data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update profile"
            )
        
        profile = profile_response.data[0]
        
        return UserResponse(
            id=profile["id"],
            email=profile["email"],
            name=profile["name"],
            phone=profile.get("phone"),
            role=profile.get("role", "user"),
            avatar_url=profile.get("avatar_url"),
            created_at=profile.get("created_at")
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/forgot-password")
async def forgot_password(
    email: str,
    supabase: Client = Depends(get_supabase_client)
):
    """Send password reset email"""
    try:
        supabase.auth.reset_password_for_email(email, {
            "redirect_to": "http://localhost:3000/reset-password"
        })
        
        return {"message": "Password reset email sent"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/reset-password")
async def reset_password(
    new_password: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    supabase: Client = Depends(get_supabase_client)
):
    """Reset password with new token"""
    try:
        if not credentials:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated"
            )
        
        supabase.auth.update_user({
            "password": new_password
        })
        
        return {"message": "Password updated successfully"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
