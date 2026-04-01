from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

from app.services.auth_service import direct_auth_service
from app.services.supabase_service import supabase_service
from app.config import get_settings

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()
settings = get_settings()

# Flag to use direct auth (bypasses Supabase Auth)
USE_DIRECT_AUTH = True


# === Request/Response Models ===

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    companion_name: Optional[str] = "Luna"

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    user_id: str
    expires_at: datetime

class RefreshRequest(BaseModel):
    refresh_token: str


# === Dependency for authenticated routes ===

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT and return user"""
    token = credentials.credentials
    
    try:
        if USE_DIRECT_AUTH:
            user = await direct_auth_service.verify_token(token)
        else:
            user = await supabase_service.verify_token(token)
        
        if not user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        return user
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


# === Endpoints ===

@router.post("/register", response_model=TokenResponse)
async def register(request: RegisterRequest):
    """Register a new user"""
    try:
        if USE_DIRECT_AUTH:
            # Use direct auth (in-memory, no email verification)
            result = await direct_auth_service.register_user(
                email=request.email,
                password=request.password
            )
        else:
            # Use Supabase Auth
            result = await supabase_service.register_user(
                email=request.email,
                password=request.password
            )
        
        if not result.get("user"):
            raise HTTPException(status_code=400, detail="Registration failed")
        
        if not result.get("session"):
            raise HTTPException(
                status_code=400, 
                detail="Registration successful but email confirmation is required."
            )
        
        user_id = result["user"]["id"]
        
        # Store user profile in memory for direct auth
        if USE_DIRECT_AUTH:
            await direct_auth_service.create_profile(
                user_id=user_id,
                email=request.email,
                name=request.name,
                companion_name=request.companion_name
            )
        else:
            # Create user profile in database
            try:
                await supabase_service.create_user_profile(
                    user_id=user_id,
                    email=request.email,
                    name=request.name,
                    companion_name=request.companion_name
                )
            except Exception as profile_error:
                print(f"Profile creation note: {profile_error}")
            
            try:
                await supabase_service.create_proactive_settings(user_id=user_id)
            except Exception as settings_error:
                print(f"Proactive settings note: {settings_error}")
        
        return TokenResponse(
            access_token=result["session"]["access_token"],
            refresh_token=result["session"]["refresh_token"],
            user_id=user_id,
            expires_at=datetime.fromtimestamp(result["session"]["expires_at"])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Login user"""
    try:
        if USE_DIRECT_AUTH:
            result = await direct_auth_service.login_user(
                email=request.email,
                password=request.password
            )
        else:
            result = await supabase_service.login_user(
                email=request.email,
                password=request.password
            )
        
        if not result.get("session"):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        return TokenResponse(
            access_token=result["session"]["access_token"],
            refresh_token=result["session"]["refresh_token"],
            user_id=result["user"]["id"],
            expires_at=datetime.fromtimestamp(result["session"]["expires_at"])
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshRequest):
    """Refresh access token"""
    try:
        if USE_DIRECT_AUTH:
            result = await direct_auth_service.refresh_session(request.refresh_token)
        else:
            result = await supabase_service.refresh_session(request.refresh_token)
        
        if not result.get("session"):
            raise HTTPException(status_code=401, detail="Invalid refresh token")
        
        return TokenResponse(
            access_token=result["session"]["access_token"],
            refresh_token=result["session"]["refresh_token"],
            user_id=result["user"]["id"],
            expires_at=datetime.fromtimestamp(result["session"]["expires_at"])
        )
        
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/logout")
async def logout(user = Depends(get_current_user)):
    """Logout user"""
    try:
        if USE_DIRECT_AUTH:
            await direct_auth_service.logout_user()
        else:
            await supabase_service.logout_user()
        return {"message": "Logged out successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/me")
async def get_me(user = Depends(get_current_user)):
    """Get current user profile"""
    if USE_DIRECT_AUTH:
        return {
            "id": user["id"],
            "email": user["email"],
            "name": user.get("email", "").split("@")[0],
            "companion_name": "Luna"
        }
    
    profile = await supabase_service.get_user_profile(user["id"])
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.get("/users")
async def get_all_users():
    """Debug endpoint: Get all registered users (direct auth only)"""
    if USE_DIRECT_AUTH:
        return {"users": direct_auth_service.get_all_users()}
    raise HTTPException(status_code=404, detail="Not available")
