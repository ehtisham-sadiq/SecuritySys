from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend import models, schemas
from backend.database import get_db
from backend.auth import get_current_user

router = APIRouter()

@router.get("/users/me", response_model=schemas.UserInfo)
async def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user
