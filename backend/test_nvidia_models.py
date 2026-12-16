import requests
import os
from app.core.config import settings

# Test NVIDIA API directly
headers = {
    "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
    "Content-Type": "application/json"
}

# List available models
response = requests.get(f"{settings.NVIDIA_BASE_URL}/models", headers=headers)
print("Models Response:", response.status_code)
print(response.json())