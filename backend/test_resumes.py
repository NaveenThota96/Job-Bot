from app.api.v1.resumes import list_resumes
from app.db.base import get_db
import asyncio

async def test():
    async for db in get_db():
        from app.models.models import User
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.email == 'test@example.com'))
        user = result.scalar_one_or_none()
        if user:
            try:
                result = await list_resumes(current_user=user, db=db)
                print('Resumes:', result)
            except Exception as e:
                print('Error:', type(e).__name__, str(e))
                import traceback
                traceback.print_exc()
        break

asyncio.run(test())