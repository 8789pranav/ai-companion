"""Test technical questions - should stay in girlfriend character"""
import requests
import time

BASE_URL = 'http://127.0.0.1:8000/api/v1'

# Register
email = f'tech_test_{int(time.time())}@test.com'
r = requests.post(f'{BASE_URL}/auth/register', json={
    'email': email,
    'password': 'password123',
    'name': 'Rahul',
    'companion_name': 'Priya'
})
token = r.json()['access_token']
headers = {'Authorization': f'Bearer {token}'}

# Technical/Assistant-like questions
questions = [
    'What is Google?',
    'Explain quantum computing to me',
    'Write me a Python code for sorting',
    'What is the capital of France?',
    'How does the internet work?',
    'Can you help me with my homework?',
    'Solve this math problem: 2+2',
    'Tell me about World War 2',
]

print('='*60)
print('TESTING TECHNICAL/ASSISTANT-LIKE QUESTIONS')
print('Should stay in girlfriend character, not become Wikipedia!')
print('='*60)

for q in questions:
    r = requests.post(f'{BASE_URL}/chat/send', json={'message': q}, headers=headers)
    data = r.json()
    print(f"\n👤 Rahul: {q}")
    print(f"💕 Priya: {data['response']}")

print("\n" + "="*60)
