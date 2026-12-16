import asyncio
from app.services.ai_matching import ai_matching

async def test():
    result = await ai_matching._match_with_nvidia('Test prompt: respond with JSON {"test": "ok"}')
    print('NVIDIA Response:', result)

asyncio.run(test())