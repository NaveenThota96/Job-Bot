from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List, Any
from datetime import datetime
from app.api.deps import get_db, get_current_user
from app.models.models import User, PortalCredential as PortalCredentialModel, PortalType
from app.schemas.schemas import PortalCredential as PortalCredentialSchema, PortalCredentialCreate, PortalCredentialUpdate, PortalCredentialBase
from app.core.security import encrypt_password, decrypt_password

router = APIRouter()


@router.get("/", response_model=List[PortalCredentialSchema])
async def list_credentials(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(PortalCredentialModel).where(PortalCredentialModel.user_id == current_user.id)
    )
    creds = result.scalars().all()
    return creds


@router.post("/", response_model=PortalCredentialSchema)
async def create_credential(
    cred_in: PortalCredentialCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(PortalCredentialModel).where(
            and_(
                PortalCredentialModel.user_id == current_user.id,
                PortalCredentialModel.portal == PortalType(cred_in.portal.value)
            )
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Credential for this portal already exists")
    
    cred = PortalCredentialModel(
        user_id=current_user.id,
        portal=PortalType(cred_in.portal.value),
        email=cred_in.email,
        password_encrypted=encrypt_password(cred_in.password)
    )
    db.add(cred)
    await db.commit()
    await db.refresh(cred)
    return cred


@router.patch("/{credential_id}", response_model=PortalCredentialSchema)
async def update_credential(
    credential_id: int,
    cred_in: PortalCredentialUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(PortalCredentialModel).where(
            and_(PortalCredentialModel.id == credential_id, PortalCredentialModel.user_id == current_user.id)
        )
    )
    cred = result.scalar_one_or_none()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    if cred_in.password is not None:
        cred.password_encrypted = encrypt_password(cred_in.password)
    if cred_in.is_active is not None:
        cred.is_active = cred_in.is_active
    
    await db.commit()
    await db.refresh(cred)
    return cred


@router.delete("/{credential_id}")
async def delete_credential(
    credential_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(PortalCredentialModel).where(
            and_(PortalCredentialModel.id == credential_id, PortalCredentialModel.user_id == current_user.id)
        )
    )
    cred = result.scalar_one_or_none()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    await db.delete(cred)
    await db.commit()
    return {"message": "Credential deleted successfully"}


@router.post("/{credential_id}/test")
async def test_credential(
    credential_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> Any:
    result = await db.execute(
        select(PortalCredentialModel).where(
            and_(PortalCredentialModel.id == credential_id, PortalCredentialModel.user_id == current_user.id)
        )
    )
    cred = result.scalar_one_or_none()
    if not cred:
        raise HTTPException(status_code=404, detail="Credential not found")
    
    from app.services.portal_adapters import get_adapter
    adapter = await get_adapter(cred.portal)
    await adapter.init_browser()
    
    success = await adapter.login(cred.email, decrypt_password(cred.password_encrypted))
    
    await adapter.close()
    
    if success:
        cred.last_login = datetime.utcnow()
        cred.login_error = None
        await db.commit()
        return {"success": True, "message": "Login successful"}
    else:
        cred.login_error = "Login failed"
        await db.commit()
        return {"success": False, "message": "Login failed"}