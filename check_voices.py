"""Check Cartesia voices for Hindi support"""
import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('CARTESIA_API_KEY')
headers = {'X-API-Key': api_key, 'Cartesia-Version': '2024-06-10'}

# Get all voices
resp = requests.get('https://api.cartesia.ai/voices', headers=headers)
voices = resp.json()

print('=' * 60)
print('CARTESIA VOICES - HINDI/INDIAN SEARCH')
print('=' * 60)

hindi_voices = []
for v in voices:
    desc = str(v.get('description', '')).lower()
    name = str(v.get('name', '')).lower()
    lang = str(v.get('language', ''))
    
    # Check for Hindi/Indian related
    if any(x in desc for x in ['hindi', 'indian', 'india', 'bollywood']) or \
       any(x in name for x in ['hindi', 'indian', 'india', 'priya', 'shreya', 'rani']) or \
       lang == 'hi':
        hindi_voices.append(v)
        print(f"\nName: {v['name']}")
        print(f"ID: {v['id']}")
        print(f"Language: {v.get('language', 'N/A')}")
        print(f"Gender: {v.get('gender', 'N/A')}")
        desc_text = v.get('description', 'N/A')
        if len(desc_text) > 150:
            desc_text = desc_text[:150] + '...'
        print(f"Description: {desc_text}")
        print('-' * 50)

print(f'\n\nTotal Hindi/Indian voices found: {len(hindi_voices)}')

# Also show all female voices
print('\n' + '=' * 60)
print('ALL FEMALE VOICES (for Hindi TTS)')
print('=' * 60)

female_voices = [v for v in voices if v.get('gender', '').lower() == 'female']
for v in female_voices[:20]:  # First 20
    print(f"{v['name']:30} | {v['id']}")

print(f'\nTotal female voices: {len(female_voices)}')
