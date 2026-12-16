import requests
import os
from app.core.config import settings

# Test NVIDIA chat completion - try different auth formats
headers1 = {
    "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
    "Content-Type": "application/json"
}

headers2 = {
    "Authorization": settings.NVIDIA_API_KEY,
    "Content-Type": "application/json"
}

headers3 = {
    "api-key": settings.NVIDIA_API_KEY,
    "Content-Type": "application/json"
}

data = {
    "model": "nvidia/nemotron-3-ultra-550b-a55b",
    "messages": [
        {"role": "user", "content": 'Test prompt: respond with JSON {"test": "ok"}'}
    ],
    "temperature": 0.3,
    "max_tokens": 100,
    "response_format": {"type": "json_object"}
}

for i, headers in enumerate([headers1, headers2, headers3], 1):
    response = requests.post(f"{settings.NVIDIA_BASE_URL}/chat/completions", headers=headers, json=data)
    print(f"Attempt {i}: {response.status_code}")
    if response.status_code != 200:
        print(response.json())
    else:
        print("SUCCESS!")
        print(response.json())
        break