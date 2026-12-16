from app.api.deps import get_db
from app.core.security import verify_password
from app.models.models import User
from sqlalchemy import select
import asyncio

async def test():
    async for db in get_db():
        result = await db.execute(select(User).where(User.email == 'test@example.com'))
        user = result.scalar_one_or_none()
        if user:
            print('User found:', user.id, user.email, user.hashed_password[:20])
            print('Verify:', verify_password('password123', user.hashed_password))
        else:
            print('User not found')
        break

asyncio.run(test())