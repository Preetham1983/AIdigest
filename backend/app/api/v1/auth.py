from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Response, Depends
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from app.config import settings
from app.core.exceptions import AuthenticationError
from app.core.auth import verify_password, create_access_token, get_current_user
from app.dependencies import DbSession
from app.models.user import User

from sqlalchemy import select

router = APIRouter()
security = HTTPBearer()


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class UserResponse(BaseModel):
    id: int
    username: str


@router.post("/login", response_model=LoginResponse)
async def login(body: LoginRequest, response: Response, db: DbSession):
    result = await db.execute(select(User).where(User.username == body.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(body.password, user.hashed_password):
        raise AuthenticationError("Invalid username or password")

    token = create_access_token({"sub": user.username})

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=settings.APP_ENV == "production",
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
    )

    return LoginResponse(access_token=token, username=user.username)


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logged out"}


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)):
    return UserResponse(id=current_user.id, username=current_user.username)
