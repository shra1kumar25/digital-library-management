from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["User Roles"])


class RoleUpdate(BaseModel):
    role: UserRole


# Get logged-in user's profile
@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


# Student access - Admin and Librarian
@router.get("/students")
def get_students(
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.LIBRARIAN)),
):
    return {"message": "Student access authorized"}


# College management dashboard
@router.get("/management")
def management_dashboard(
    current_user: User = Depends(
        require_roles(UserRole.COLLEGE_MANAGEMENT, UserRole.ADMIN)
    ),
):
    return {"message": "College management access authorized"}


# Admin dashboard
@router.get("/admin")
def admin_dashboard(
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    return {"message": "Admin access authorized"}


# Admin can update another user's role
@router.put("/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: int,
    role_data: RoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot change your own role",
        )

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    user.role = role_data.role

    db.commit()
    db.refresh(user)

    return user
