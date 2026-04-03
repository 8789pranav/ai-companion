"""
Deepgram STT Service - Streaming Speech-to-Text

This service ONLY handles speech-to-text conversion.
It connects to Deepgram's streaming WebSocket API.
"""

import os
import asyncio
import logging
from typing import Callable, Optional
from deepgram import DeepgramClient, LiveTranscriptionEvents, LiveOptions

logger = logging.getLogger("stt")


class DeepgramSTT:
    """Streaming Speech-to-Text using Deepgram"""
    
    def __init__(self):
        api_key = os.getenv("DEEPGRAM_API_KEY")
        if not api_key:
            raise ValueError("DEEPGRAM_API_KEY not set")
        
        self.client = DeepgramClient(api_key)
        self.connection = None
        self.on_transcript: Optional[Callable] = None
        self.on_final_transcript: Optional[Callable] = None
        
    async def start(self, 
                    on_transcript: Callable[[str, bool], None],
                    language: str = "hi-en"):  # Hindi-English
        """
        Start streaming STT connection
        
        Args:
            on_transcript: Callback(text, is_final) for transcripts
            language: Language code (hi-en for Hinglish)
        """
        self.on_transcript = on_transcript
        
        # Configure for streaming with interim results
        options = LiveOptions(
            model="nova-2",
            language=language,
            smart_format=True,
            interim_results=True,  # Get partial results
            utterance_end_ms=1000,  # End of utterance detection
            vad_events=True,  # Voice activity detection
            encoding="linear16",
            sample_rate=48000,
            channels=1,
        )
        
        # Create connection
        self.connection = self.client.listen.live.v("1")
        
        # Set up event handlers
        self.connection.on(LiveTranscriptionEvents.Transcript, self._on_message)
        self.connection.on(LiveTranscriptionEvents.Error, self._on_error)
        self.connection.on(LiveTranscriptionEvents.Close, self._on_close)
        
        # Start connection
        if await self.connection.start(options):
            logger.info("Deepgram STT connected")
            return True
        else:
            logger.error("Failed to connect to Deepgram")
            return False
    
    async def send_audio(self, audio_data: bytes):
        """Send audio chunk to Deepgram"""
        if self.connection:
            await self.connection.send(audio_data)
    
    async def stop(self):
        """Close the connection"""
        if self.connection:
            await self.connection.finish()
            self.connection = None
            logger.info("Deepgram STT disconnected")
    
    def _on_message(self, *args, result=None, **kwargs):
        """Handle transcript message"""
        if result is None:
            return
            
        transcript = result.channel.alternatives[0].transcript
        if not transcript:
            return
        
        is_final = result.is_final
        
        logger.info(f"STT {'[FINAL]' if is_final else '[partial]'}: {transcript}")
        
        if self.on_transcript:
            self.on_transcript(transcript, is_final)
    
    def _on_error(self, *args, error=None, **kwargs):
        """Handle error"""
        logger.error(f"Deepgram error: {error}")
    
    def _on_close(self, *args, **kwargs):
        """Handle connection close"""
        logger.info("Deepgram connection closed")


# Simple test
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    
    async def test():
        stt = DeepgramSTT()
        
        def on_transcript(text, is_final):
            print(f"{'FINAL' if is_final else 'partial'}: {text}")
        
        await stt.start(on_transcript)
        print("STT ready - would need audio to test")
        await asyncio.sleep(2)
        await stt.stop()
    
    asyncio.run(test())
