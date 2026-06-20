from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.jwt import get_current_user
from database import get_db
from models.user import User
from schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/agents", response_model=List[UserResponse])
def list_agents(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    agents = db.query(User).filter(User.role == "agent").all()
    return [UserResponse.model_validate(a) for a in agents]
