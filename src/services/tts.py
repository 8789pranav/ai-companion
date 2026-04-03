"""
Cartesia TTS Service - Streaming Text-to-Speech

This service ONLY handles speech synthesis.
Uses Cartesia Sonic-3 for ultra-low-latency streaming.
"""

import os
import asyncio
import logging
from typing import AsyncGenerator

logger = logging.getLogger("tts")

# Cartesia voice IDs - Indian female voices
VOICE_IDS = {
    "priya": "248be419-c632-4f23-adf1-5324ed7dbf1d",  # Custom Hindi voice
    "sweet_lady": "c2ac25f9-ecc4-4f56-9095-651354df60c0",  # Sweet lady
    "indian_female": "638efaaa-4d0c-442e-b701-3fae16aad012",  # Indian accent
}


class CartesiaTTS:
    """Streaming TTS using Cartesia Sonic-3"""
    
    def __init__(self, voice_id: str = None):
        self.api_key = os.getenv("CARTESIA_API_KEY")
        if not self.api_key:
            raise ValueError("CARTESIA_API_KEY not set")
        
        # Default to Indian female voice
        self.voice_id = voice_id or VOICE_IDS.get("indian_female") or VOICE_IDS["sweet_lady"]
        
        # Audio config - must match LiveKit
        self.sample_rate = 48000
        self.model_id = "sonic-2"  # Latest fast model
        
        logger.info(f"TTS initialized with voice: {self.voice_id}")
    
    async def synthesize_stream(self, text: str) -> AsyncGenerator[bytes, None]:
        """
        Stream audio from text using WebSocket
        
        Args:
            text: Text to synthesize (Hinglish supported)
            
        Yields:
            PCM audio chunks (48kHz, 16-bit, mono)
        """
        try:
            import websockets
            import json
            import base64
            
            ws_url = "wss://api.cartesia.ai/tts/websocket"
            
            async with websockets.connect(
                ws_url,
                additional_headers={"X-API-Key": self.api_key}
            ) as ws:
                
                # Send synthesis request
                request = {
                    "context_id": "priya_voice",
                    "model_id": self.model_id,
                    "transcript": text,
                    "voice": {
                        "mode": "id",
                        "id": self.voice_id
                    },
                    "output_format": {
                        "container": "raw",
                        "encoding": "pcm_s16le",
                        "sample_rate": self.sample_rate
                    },
                    "language": "hi"  # Hindi
                }
                
                await ws.send(json.dumps(request))
                logger.info(f"TTS request sent: {text[:50]}...")
                
                # Receive audio chunks
                async for message in ws:
                    data = json.loads(message)
                    
                    if data.get("type") == "chunk":
                        audio_b64 = data.get("data")
                        if audio_b64:
                            audio_bytes = base64.b64decode(audio_b64)
                            yield audio_bytes
                    
                    elif data.get("type") == "done":
                        logger.info("TTS synthesis complete")
                        break
                    
                    elif data.get("error"):
                        logger.error(f"TTS error: {data['error']}")
                        break
                        
        except ImportError:
            logger.warning("websockets not installed, using REST fallback")
            async for chunk in self._synthesize_rest(text):
                yield chunk
        except Exception as e:
            logger.error(f"TTS WebSocket error: {e}, trying REST fallback")
            async for chunk in self._synthesize_rest(text):
                yield chunk
    
    async def _synthesize_rest(self, text: str) -> AsyncGenerator[bytes, None]:
        """REST API fallback for TTS"""
        import httpx
        
        url = "https://api.cartesia.ai/tts/bytes"
        
        headers = {
            "X-API-Key": self.api_key,
            "Cartesia-Version": "2024-06-10",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model_id": self.model_id,
            "transcript": text,
            "voice": {
                "mode": "id", 
                "id": self.voice_id
            },
            "output_format": {
                "container": "raw",
                "encoding": "pcm_s16le",
                "sample_rate": self.sample_rate
            },
            "language": "hi"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            async with client.stream("POST", url, json=payload, headers=headers) as response:
                if response.status_code != 200:
                    error = await response.aread()
                    logger.error(f"TTS REST error: {error}")
                    return
                
                async for chunk in response.aiter_bytes(chunk_size=4096):
                    yield chunk
    
    async def synthesize(self, text: str) -> bytes:
        """Non-streaming version - returns full audio"""
        audio_data = b""
        async for chunk in self.synthesize_stream(text):
            audio_data += chunk
        return audio_data


# Simple test
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    async def test():
        tts = CartesiaTTS()
        
        test_texts = [
            "Hello jaan! Kaisi ho tum?",
            "Main tumhare baare mein soch rahi thi",
            "Tum bahut pyaare ho yaar!"
        ]
        
        for text in test_texts:
            print(f"\nSynthesizing: {text}")
            
            total_bytes = 0
            async for chunk in tts.synthesize_stream(text):
                total_bytes += len(chunk)
                print(f"  Received {len(chunk)} bytes")
            
            print(f"  Total: {total_bytes} bytes")
            
            # Calculate duration
            duration = total_bytes / (48000 * 2)  # 48kHz, 16-bit
            print(f"  Duration: {duration:.2f} seconds")
    
    asyncio.run(test())
