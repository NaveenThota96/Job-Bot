from app.api.v1.auth import login
from app.db.base import get_db
from fastapi.security import OAuth2PasswordRequestForm
import asyncio

async def test():
    async for db in get_db():
        form_data = OAuth2PasswordRequestForm(username="test@example.com", password="password123")
        try:
            result = await login(db=db, form_data=form_data)
            print('Login result:', result)
        except Exception as e:
            print('Error:', type(e).__name__, str(e))
            import traceback
            traceback.print_exc()
        break

asyncio.run(test())