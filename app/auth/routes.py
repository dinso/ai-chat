import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.schemas import AuthResponse, LoginRequest, RegisterRequest
from app.auth.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.db.models import User
from app.db.session import get_db
from app.users.schemas import UserResponse

auth_router = APIRouter(prefix="/api/auth", tags=["authentication"])
_db_dependency = Depends(get_db)


@auth_router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(payload: RegisterRequest, db: Session = _db_dependency) -> AuthResponse:
    user_id = uuid.uuid4()
    user = User(
        id=user_id,
        auth_provider="local",
        auth_subject=str(user_id),
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=str(payload.email),
        password_hash=hash_password(payload.password),
    )
    access_token = create_access_token(user_id)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    db.refresh(user)
    return AuthResponse(
        access_token=access_token,
        user=UserResponse.model_validate(user),
    )


@auth_router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = _db_dependency) -> AuthResponse:
    user = db.scalar(select(User).where(User.email == str(payload.email)))
    if (
        user is None
        or user.password_hash is None
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return AuthResponse(
        access_token=create_access_token(user.id),
        user=UserResponse.model_validate(user),
    )
