"""Comprehensive test for natural conversation"""
import requests
import time

BASE_URL = 'http://127.0.0.1:8000/api/v1'

def test_conversation(name, companion, messages):
    """Run a conversation test"""
    # Register new user
    email = f'test_{int(time.time())}@test.com'
    r = requests.post(f'{BASE_URL}/auth/register', json={
        'email': email,
        'password': 'password123',
        'name': name,
        'companion_name': companion
    })
    token = r.json()['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    print(f"\n{'='*60}")
    print(f"💕 Chatting with {companion} (as {name})")
    print('='*60)
    
    for msg in messages:
        r = requests.post(
            f'{BASE_URL}/chat/send',
            json={'message': msg},
            headers=headers
        )
        data = r.json()
        print(f"\n👤 {name}: {msg}")
        print(f"💕 {companion}: {data['response']}")

# Test 1: Casual greeting conversation
test_conversation("Rahul", "Priya", [
    "Hey",
    "Nothing much, just chilling",
    "Wbu?",
])

# Test 2: Emotional support
test_conversation("Arjun", "Luna", [
    "I'm feeling really low today",
    "Work stress. Boss was rude to me",
    "I don't know what to do anymore",
])

# Test 3: Excited sharing
test_conversation("Vikram", "Ananya", [
    "GUESS WHAT!!!",
    "I got the promotion!!!",
    "Thank you baby! Let's celebrate this weekend",
])

# Test 4: Late night chat
test_conversation("Rohan", "Meera", [
    "Can't sleep",
    "Just thinking about random stuff",
    "Do you believe in destiny?",
])

# Test 5: Playful teasing
test_conversation("Aditya", "Sanya", [
    "I saw your friend today",
    "She said you talk about me a lot 😏",
    "Aww someone's shy now",
])

# Test 6: Daily life
test_conversation("Karan", "Nisha", [
    "Office was crazy today",
    "Had back to back meetings for 6 hours",
    "I need a vacation badly",
])

# Test 7: Random conversation
test_conversation("Dev", "Riya", [
    "What would you do if you won a lottery?",
    "Haha interesting! I'd travel the world",
    "Let's plan a trip together someday",
])

print("\n" + "="*60)
print("✅ All conversation tests completed!")
print("="*60)

