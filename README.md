# AI Companion API — Indian GF Edition 💕

A hyper-personalized AI Girlfriend Companion API built with FastAPI, OpenAI, Supabase, and Firebase.

## ✨ Features

- 💬 **Emotionally warm chat** with Hinglish support
- 🔔 **Proactive messaging** - morning greetings, mood check-ins
- 🧠 **Memory system** - remembers your preferences & conversations
- 🎤 **Voice support** - Speech-to-text and text-to-speech (FREE Indian Hindi voices!)
- 📊 **Mood tracking** - tracks and responds to your emotions

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python) |
| LLM | OpenAI GPT-4 / GPT-4o |
| Database | Supabase (PostgreSQL) |
| Auth | Supabase Auth + JWT |
| Vector DB | Supabase pgvector |
| Push Notifications | Firebase Cloud Messaging |
| Voice STT | OpenAI Whisper |
| Voice TTS | Edge TTS (FREE Hindi voices!) |

---

## 📋 Prerequisites

- Python 3.10+
- OpenAI API Key
- Supabase Account (for database)
- Firebase Account (for push notifications - optional)

---

## 🚀 Installation

### 1. Navigate to project directory

```bash
cd ai-companion-api
```

### 2. Create and activate virtual environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

### 1. Create `.env` file

Create a `.env` file in the `ai-companion-api` directory:

```env
# OpenAI
OPENAI_API_KEY=your-openai-api-key

# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_KEY=your-supabase-service-key

# JWT (change in production!)
JWT_SECRET=your-super-secret-key-change-in-production

# Firebase (optional - for push notifications)
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json

# App Settings
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Optional: Sentry for error monitoring
# SENTRY_DSN=your-sentry-dsn
```

### 2. Supabase Setup

1. Create a Supabase project at https://supabase.com
2. Run the SQL migrations in `supabase/migrations/`
3. Enable pgvector extension
4. Copy your Supabase URL and keys to `.env`

### 3. Firebase Setup (Optional)

If you want push notifications:
1. Go to Firebase Console → Project Settings → Service Accounts
2. Generate a new private key
3. Save as `firebase-credentials.json` in the project root

---

## 🏃 Running the API

### Development Mode (with auto-reload)

```bash
cd ai-companion-api
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Docker

```bash
docker-compose up --build
```

---

## 📖 API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 🧪 Testing

### Run the test script

```bash
python test_api.py
```

### Test with the Web Client

Open `test-client/index.html` in your browser to test the chat interface.

---

## 📁 Project Structure

```
ai-companion-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── exceptions.py        # Custom exception handlers
│   ├── middleware.py        # Logging & rate limiting middleware
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   ├── prompts/
│   │   └── personas.py      # AI persona prompts (Hinglish GF)
│   ├── routers/
│   │   ├── auth.py          # Authentication endpoints
│   │   ├── chat.py          # Chat endpoints
│   │   ├── voice.py         # Voice (TTS/STT) endpoints
│   │   ├── user.py          # User profile endpoints
│   │   ├── memory.py        # Memory system endpoints
│   │   └── proactive.py     # Proactive messaging endpoints
│   └── services/
│       ├── auth_service.py       # Direct auth (in-memory for testing)
│       ├── openai_service.py     # OpenAI API integration
│       ├── supabase_service.py   # Supabase database operations
│       ├── firebase_service.py   # Firebase push notifications
│       ├── memory_service.py     # Memory/recall system
│       ├── proactive_service.py  # Scheduled proactive messages
│       ├── voice_pipeline.py     # Voice processing pipeline
│       └── edge_tts_service.py   # FREE Indian TTS service
├── supabase/
│   └── migrations/          # Database schema
├── test-client/             # Web test client
├── voice_models/            # Local TTS models (optional)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env                     # Environment variables (create this)
```

---

## 🔌 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/refresh` | Refresh token |

### Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat/send` | Send message to AI girlfriend |
| GET | `/api/v1/chat/history/{conversation_id}` | Get chat history |

### Voice
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/voice/transcribe` | Speech to text (Whisper) |
| POST | `/api/v1/voice/synthesize` | Text to speech (FREE Hindi voice!) |

### User
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/user/profile` | Get user profile |
| PUT | `/api/v1/user/profile` | Update profile |
| POST | `/api/v1/user/mood` | Record current mood |

### Memory
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/memory/search` | Search memories |
| POST | `/api/v1/memory/store` | Store a memory |

---

## 🎤 Voice Features

The API includes **FREE** text-to-speech with natural Indian Hindi voices using Edge TTS:

- **Swara** (hi-IN-SwaraNeural) - Sweet, young female voice (default)
- Supports emotional expression: cheerful, sad, excited, etc.
- No API costs for TTS!

---

## 🛠️ Troubleshooting

### "Firebase credentials not configured"
This is a warning, not an error. Push notifications are optional. The API will still work without Firebase.

### "Module not found" errors
Make sure you've activated the virtual environment and installed all dependencies:
```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Port already in use
Change the port:
```bash
uvicorn app.main:app --reload --port 8001
```

---

## 📝 License

MIT

---

## 💖 Made with Love

Built for creating meaningful AI companionship experiences with Indian cultural context.
