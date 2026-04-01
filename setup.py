#!/usr/bin/env python
"""
Setup and initialization script for AI Companion API
"""
import os
import sys
from pathlib import Path

def check_env():
    """Check if required environment variables are set"""
    required = [
        "OPENAI_API_KEY",
        "SUPABASE_URL",
        "SUPABASE_KEY",
    ]
    
    optional = [
        "FIREBASE_CREDENTIALS_PATH",
        "FIREBASE_CREDENTIALS_JSON"
    ]
    
    missing = []
    for var in required:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        print("❌ Missing required environment variables:")
        for var in missing:
            print(f"   - {var}")
        return False
    
    # Check Firebase (at least one should be set)
    if not os.getenv("FIREBASE_CREDENTIALS_PATH") and not os.getenv("FIREBASE_CREDENTIALS_JSON"):
        print("⚠️  Warning: No Firebase credentials configured.")
        print("   Push notifications will not work.")
        print("   Set either FIREBASE_CREDENTIALS_PATH or FIREBASE_CREDENTIALS_JSON")
    
    print("✅ All required environment variables are set")
    return True


def check_dependencies():
    """Check if all required packages are installed"""
    packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("openai", "OpenAI"),
        ("supabase", "Supabase"),
        ("firebase_admin", "Firebase Admin"),
        ("apscheduler", "APScheduler"),
    ]
    
    missing = []
    for package, name in packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(name)
    
    if missing:
        print("❌ Missing required packages:")
        for pkg in missing:
            print(f"   - {pkg}")
        print("\nRun: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True


def show_setup_instructions():
    """Display setup instructions"""
    instructions = """
╔════════════════════════════════════════════════════════════════╗
║           AI Companion API - Setup Instructions                 ║
╚════════════════════════════════════════════════════════════════╝

1️⃣  CREATE A SUPABASE PROJECT
   → Go to https://supabase.com
   → Create a new project
   → Run the SQL in: supabase/migrations/001_initial_schema.sql
   → Copy your project URL and anon/service key

2️⃣  GET OPENAI API KEY
   → Go to https://platform.openai.com/api-keys
   → Create a new API key

3️⃣  SETUP FIREBASE (for push notifications)
   → Go to https://console.firebase.google.com
   → Create a project (or use existing)
   → Go to Project Settings → Service Accounts
   → Generate new private key (JSON file)
   → Save as firebase-credentials.json

4️⃣  CREATE .env FILE
   Copy .env.example to .env and fill in your values:
   
   OPENAI_API_KEY=sk-...
   SUPABASE_URL=https://xxx.supabase.co
   SUPABASE_KEY=eyJ...
   FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json

5️⃣  INSTALL DEPENDENCIES
   pip install -r requirements.txt

6️⃣  RUN THE API
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

7️⃣  TEST THE API
   → Open http://localhost:8000/docs for Swagger UI
   → Try registering a user and sending messages!

═══════════════════════════════════════════════════════════════════
"""
    print(instructions)


def main():
    """Main setup function"""
    print("\n🤖 AI Companion API Setup\n")
    
    # Check if .env exists
    env_file = Path(".env")
    if not env_file.exists():
        print("⚠️  No .env file found")
        show_setup_instructions()
        sys.exit(1)
    
    # Load .env
    from dotenv import load_dotenv
    load_dotenv()
    
    # Run checks
    env_ok = check_env()
    deps_ok = check_dependencies()
    
    if env_ok and deps_ok:
        print("\n✅ Setup complete! You can start the server:\n")
        print("   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000\n")
    else:
        print("\n❌ Setup incomplete. Please fix the issues above.\n")
        show_setup_instructions()
        sys.exit(1)


if __name__ == "__main__":
    main()
