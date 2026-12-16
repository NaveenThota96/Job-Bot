import requests
import os
from app.core.config import settings

# Test NVIDIA chat completion directly
headers = {
    "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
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

response = requests.post(f"{settings.NVIDIA_BASE_URL}/chat/completions", headers=headers, json=data)
print("Chat Response:", response.status_code)
print(response.json())