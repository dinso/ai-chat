from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.security import get_current_user, hash_password
from app.db.models import User
from app.db.session import get_db
from app.users.schemas import UserResponse, UserUpdateRequest

users_router = APIRouter(prefix="/api/users", tags=["users"])
_db_dependency = Depends(get_db)
_current_user_dependency = Depends(get_current_user)


@users_router.get("/me", response_model=UserResponse)
def read_account(
    current_user: User = _current_user_dependency,
) -> UserResponse:
    return UserResponse.model_validate(current_user)


@users_router.patch("/me", response_model=UserResponse)
def update_account(
    payload: UserUpdateRequest,
    db: Session = _db_dependency,
    current_user: User = _current_user_dependency,
) -> UserResponse:
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Provide at least one field to update.",
        )
    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Account fields cannot be null.",
        )

    if "password" in updates:
        current_user.password_hash = hash_password(updates.pop("password"))
    for field, value in updates.items():
        setattr(current_user, field, str(value) if field == "email" else value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        ) from exc
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)


@users_router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    db: Session = _db_dependency,
    current_user: User = _current_user_dependency,
) -> Response:
    db.delete(current_user)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
