# Priya - Hindi GF Voice Companion

A low-latency voice AI companion using proper service separation.

## Architecture

```
+--------------------------- CLIENT ---------------------------+
| Web/Mobile App (mic capture, speaker playback)              |
+------------------------------+------------------------------+
                               |
                               v
+---------------------- LIVEKIT / WEBRTC ---------------------+
| LiveKit Room (transport only)                               |
| - User publishes audio track                                |
| - Agent subscribes to user audio                            |
| - Agent publishes reply audio                               |
+------------------------------+------------------------------+
                               |
                               v
+--------------------- AI ORCHESTRATOR -----------------------+
| - Session manager                                           |
| - Persona engine                                            |
| - Context manager                                           |
| - Memory service                                            |
+----------+-------------------+------------------+-----------+
           |                   |                  |
           v                   v                  v
    +------------+      +------------+     +------------+
    | Deepgram   |      | OpenAI     |     | Cartesia   |
    | STT        |      | LLM        |     | TTS        |
    | (streaming)|      | (streaming)|     | (streaming)|
    +------------+      +------------+     +------------+
```

## Services

| Service | Role | Why |
|---------|------|-----|
| LiveKit | Transport | WebRTC rooms, bidirectional audio |
| Deepgram | STT | Streaming transcription with interim results |
| OpenAI | LLM | Context-aware response generation |
| Cartesia | TTS | Low-latency streaming speech synthesis |
| Orchestrator | Brain | Persona, memory, anti-repetition |

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Run the agent
python -m src.agent dev
```

## Environment Variables

See `.env.example` for required API keys.
