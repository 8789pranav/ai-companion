"""
Simple API server for Priya Voice Chat

Provides:
- LiveKit token generation with agent dispatch
- Room creation with agent
- Health check
"""

import os
import asyncio
import logging
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from livekit import api

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(title="Priya API")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Serve the frontend"""
    return FileResponse("test-client/priya.html")


@app.get("/health")
async def health():
    """Health check"""
    return {"status": "ok", "service": "priya-api"}


@app.get("/api/livekit/token")
async def get_livekit_token(
    room: str = Query(..., description="Room name"),
    identity: str = Query(..., description="User identity"),
):
    """Generate LiveKit access token and dispatch agent"""
    
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    livekit_url = os.getenv("LIVEKIT_URL")
    
    if not api_key or not api_secret:
        return {"error": "LiveKit credentials not configured"}
    
    logger.info(f"Creating room and dispatching agent for {identity} in {room}")
    
    # Create LiveKit API client
    lk_api = api.LiveKitAPI(
        url=livekit_url,
        api_key=api_key,
        api_secret=api_secret,
    )
    
    try:
        # Create the room first (if it doesn't exist)
        room_service = lk_api.room
        try:
            await room_service.create_room(
                api.CreateRoomRequest(
                    name=room,
                    empty_timeout=60 * 5,  # 5 minutes
                    max_participants=2,
                )
            )
            logger.info(f"Room created: {room}")
        except Exception as e:
            logger.info(f"Room may already exist: {e}")
        
        # Dispatch the agent to the room
        agent_dispatch = lk_api.agent_dispatch
        try:
            dispatch = await agent_dispatch.create_dispatch(
                api.CreateAgentDispatchRequest(
                    room=room,
                    agent_name="priya-agent",
                )
            )
            logger.info(f"Agent dispatched: {dispatch.agent_name} to {room}")
        except Exception as e:
            logger.error(f"Agent dispatch error: {e}")
        
    except Exception as e:
        logger.error(f"API error: {e}")
    finally:
        await lk_api.aclose()
    
    # Create access token for the user
    token = api.AccessToken(api_key, api_secret) \
        .with_identity(identity) \
        .with_name(identity) \
        .with_grants(api.VideoGrants(
            room_join=True,
            room=room,
            can_publish=True,
            can_subscribe=True,
            can_publish_data=True,
        ))
    
    jwt_token = token.to_jwt()
    
    logger.info(f"Token generated for {identity}")
    
    return {
        "token": jwt_token,
        "room": room,
        "identity": identity,
        "url": livekit_url,
    }


@app.get("/api/config")
async def get_config():
    """Get public config for frontend"""
    return {
        "livekit_url": os.getenv("LIVEKIT_URL"),
    }


# Mount static files
app.mount("/static", StaticFiles(directory="test-client"), name="static")


if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Priya API server...")
    logger.info(f"LiveKit URL: {os.getenv('LIVEKIT_URL')}")
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
