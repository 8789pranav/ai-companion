"""
API Test Script for AI Companion API
Run this script to test all API endpoints
"""

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8000/api/v1"
TEST_EMAIL = f"test_{datetime.now().strftime('%Y%m%d%H%M%S')}@test.com"
TEST_PASSWORD = "testpassword123"
TEST_NAME = "Test User"
COMPANION_NAME = "Luna"

# Store tokens
access_token = None
refresh_token = None
user_id = None
conversation_id = None


def print_result(test_name: str, success: bool, response=None, error=None):
    """Pretty print test results"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"\n{'='*60}")
    print(f"{status} | {test_name}")
    print(f"{'='*60}")
    
    if response:
        print(f"Status Code: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)}")
        except:
            print(f"Response: {response.text[:500]}")
    
    if error:
        print(f"Error: {error}")


def test_health():
    """Test 1: Health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/")
        success = response.status_code == 200
        print_result("Health Check (/)", success, response)
        return success
    except Exception as e:
        print_result("Health Check (/)", False, error=str(e))
        return False


def test_docs():
    """Test 2: API docs endpoint"""
    try:
        response = requests.get(f"{BASE_URL.replace('/api/v1', '')}/docs")
        success = response.status_code == 200
        print_result("API Docs (/docs)", success, response)
        return success
    except Exception as e:
        print_result("API Docs (/docs)", False, error=str(e))
        return False


def test_register():
    """Test 3: User registration"""
    global access_token, refresh_token, user_id
    
    try:
        payload = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "name": TEST_NAME,
            "companion_name": COMPANION_NAME
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        success = response.status_code == 200
        
        if success:
            data = response.json()
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            user_id = data.get("user_id")
        
        print_result("User Registration (POST /auth/register)", success, response)
        return success
    except Exception as e:
        print_result("User Registration (POST /auth/register)", False, error=str(e))
        return False


def test_login():
    """Test 4: User login"""
    global access_token, refresh_token, user_id
    
    try:
        payload = {
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD
        }
        
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        success = response.status_code == 200
        
        if success:
            data = response.json()
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
            user_id = data.get("user_id")
        
        print_result("User Login (POST /auth/login)", success, response)
        return success
    except Exception as e:
        print_result("User Login (POST /auth/login)", False, error=str(e))
        return False


def test_get_me():
    """Test 5: Get current user profile"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        success = response.status_code == 200
        
        print_result("Get Current User (GET /auth/me)", success, response)
        return success
    except Exception as e:
        print_result("Get Current User (GET /auth/me)", False, error=str(e))
        return False


def test_refresh_token():
    """Test 6: Refresh access token"""
    global access_token, refresh_token
    
    try:
        payload = {"refresh_token": refresh_token}
        
        response = requests.post(
            f"{BASE_URL}/auth/refresh",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        success = response.status_code == 200
        
        if success:
            data = response.json()
            access_token = data.get("access_token")
            refresh_token = data.get("refresh_token")
        
        print_result("Refresh Token (POST /auth/refresh)", success, response)
        return success
    except Exception as e:
        print_result("Refresh Token (POST /auth/refresh)", False, error=str(e))
        return False


def test_chat_send():
    """Test 7: Send chat message"""
    global conversation_id
    
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "message": "Hello! How are you today?",
            "conversation_id": None
        }
        
        response = requests.post(
            f"{BASE_URL}/chat/send",
            json=payload,
            headers=headers
        )
        
        success = response.status_code == 200
        
        if success:
            data = response.json()
            conversation_id = data.get("conversation_id")
        
        print_result("Send Chat Message (POST /chat/send)", success, response)
        return success
    except Exception as e:
        print_result("Send Chat Message (POST /chat/send)", False, error=str(e))
        return False


def test_chat_history():
    """Test 8: Get chat history"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{BASE_URL}/chat/history/{conversation_id}",
            headers=headers
        )
        
        success = response.status_code == 200
        
        print_result(f"Get Chat History (GET /chat/history/{conversation_id})", success, response)
        return success
    except Exception as e:
        print_result("Get Chat History", False, error=str(e))
        return False


def test_get_user_profile():
    """Test 9: Get user profile"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(f"{BASE_URL}/user/profile", headers=headers)
        success = response.status_code == 200
        
        print_result("Get User Profile (GET /user/profile)", success, response)
        return success
    except Exception as e:
        print_result("Get User Profile (GET /user/profile)", False, error=str(e))
        return False


def test_update_user_profile():
    """Test 10: Update user profile"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "name": "Updated Name",
            "companion_name": "Priya"
        }
        
        response = requests.put(
            f"{BASE_URL}/user/profile",
            json=payload,
            headers=headers
        )
        
        success = response.status_code == 200
        
        print_result("Update User Profile (PUT /user/profile)", success, response)
        return success
    except Exception as e:
        print_result("Update User Profile (PUT /user/profile)", False, error=str(e))
        return False


def test_get_proactive_settings():
    """Test 11: Get proactive message settings"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(f"{BASE_URL}/proactive/settings", headers=headers)
        success = response.status_code == 200
        
        print_result("Get Proactive Settings (GET /proactive/settings)", success, response)
        return success
    except Exception as e:
        print_result("Get Proactive Settings", False, error=str(e))
        return False


def test_get_memories():
    """Test 12: Get user memories"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(f"{BASE_URL}/memory/list", headers=headers)
        success = response.status_code == 200
        
        print_result("Get Memories (GET /memory/list)", success, response)
        return success
    except Exception as e:
        print_result("Get Memories", False, error=str(e))
        return False


def test_logout():
    """Test 13: User logout"""
    try:
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        
        response = requests.post(f"{BASE_URL}/auth/logout", headers=headers)
        success = response.status_code == 200
        
        print_result("User Logout (POST /auth/logout)", success, response)
        return success
    except Exception as e:
        print_result("User Logout (POST /auth/logout)", False, error=str(e))
        return False


def run_all_tests():
    """Run all API tests"""
    print("\n" + "🚀"*30)
    print("  AI COMPANION API TEST SUITE")
    print("🚀"*30)
    print(f"\nBase URL: {BASE_URL}")
    print(f"Test Email: {TEST_EMAIL}")
    print(f"Timestamp: {datetime.now().isoformat()}")
    
    results = []
    
    # Basic health checks
    results.append(("Health Check", test_health()))
    results.append(("API Docs", test_docs()))
    
    # Auth tests
    results.append(("Register", test_register()))
    
    # Only continue if registration worked OR try login
    if not access_token:
        results.append(("Login", test_login()))
    
    if access_token:
        results.append(("Get Me", test_get_me()))
        results.append(("Refresh Token", test_refresh_token()))
        
        # User profile tests
        results.append(("Get User Profile", test_get_user_profile()))
        results.append(("Update User Profile", test_update_user_profile()))
        
        # Chat tests
        results.append(("Send Chat Message", test_chat_send()))
        
        if conversation_id:
            results.append(("Get Chat History", test_chat_history()))
        
        # Other features
        results.append(("Get Proactive Settings", test_get_proactive_settings()))
        results.append(("Get Memories", test_get_memories()))
        
        # Logout
        results.append(("Logout", test_logout()))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for name, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} {name}")
    
    print(f"\n{'='*60}")
    print(f"Results: {passed}/{total} tests passed ({(passed/total)*100:.1f}%)")
    print("="*60)
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print("⚠️ Some tests failed. Check the output above for details.")


if __name__ == "__main__":
    run_all_tests()
