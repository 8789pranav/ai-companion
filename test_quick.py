"""
Quick test script to verify Priya agent is working
Uses LiveKit SDK to connect and have a conversation
"""

import os
import asyncio
import logging
from dotenv import load_dotenv

from livekit import api, rtc

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test")


async def test_agent():
    """Connect to room and test the agent"""
    
    # Generate access token
    lk_api = api.LiveKitAPI(
        url=os.getenv("LIVEKIT_URL"),
        api_key=os.getenv("LIVEKIT_API_KEY"),
        api_secret=os.getenv("LIVEKIT_API_SECRET"),
    )
    
    room_name = "test-priya-room"
    identity = "test-user"
    
    # Create token
    token = api.AccessToken(
        api_key=os.getenv("LIVEKIT_API_KEY"),
        api_secret=os.getenv("LIVEKIT_API_SECRET"),
    ).with_identity(identity).with_grants(
        api.VideoGrants(
            room_join=True,
            room=room_name,
            can_publish=True,
            can_subscribe=True,
            agent=False,
        )
    ).to_jwt()
    
    logger.info(f"Generated token for room: {room_name}")
    logger.info(f"Token: {token[:50]}...")
    
    # Connect to room
    room = rtc.Room()
    
    @room.on("participant_connected")
    def on_participant_connected(participant: rtc.RemoteParticipant):
        logger.info(f"Participant connected: {participant.identity}")
    
    @room.on("track_subscribed")
    def on_track_subscribed(
        track: rtc.Track,
        publication: rtc.RemoteTrackPublication,
        participant: rtc.RemoteParticipant,
    ):
        logger.info(f"Track subscribed: {track.kind} from {participant.identity}")
        
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            logger.info("Receiving audio from Priya!")
    
    @room.on("data_received")
    def on_data_received(data: rtc.DataPacket):
        logger.info(f"Data received: {data.data[:100]}")
    
    logger.info("Connecting to room...")
    
    await room.connect(
        url=os.getenv("LIVEKIT_URL"),
        token=token,
    )
    
    logger.info(f"Connected! Room: {room.name}")
    logger.info(f"Local participant: {room.local_participant.identity}")
    
    # Wait for agent to join
    logger.info("Waiting for Priya to join (agent should connect automatically)...")
    await asyncio.sleep(5)
    
    # Check participants
    logger.info(f"Remote participants: {len(room.remote_participants)}")
    for sid, p in room.remote_participants.items():
        logger.info(f"  - {p.identity}")
    
    # Keep connection alive
    logger.info("\nRoom is active. Press Ctrl+C to disconnect.\n")
    
    try:
        while True:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        logger.info("Disconnecting...")
    
    await room.disconnect()
    logger.info("Disconnected")


if __name__ == "__main__":
    asyncio.run(test_agent())
