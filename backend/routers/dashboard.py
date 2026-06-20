from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from auth.jwt import get_current_user
from database import get_db
from models.ticket import Ticket
from models.user import User
from schemas.dashboard import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    total = db.query(func.count(Ticket.id)).scalar() or 0
    open_count = db.query(func.count(Ticket.id)).filter(Ticket.status == "open").scalar() or 0
    in_progress = db.query(func.count(Ticket.id)).filter(Ticket.status == "in_progress").scalar() or 0
    resolved = db.query(func.count(Ticket.id)).filter(Ticket.status == "resolved").scalar() or 0
    closed = db.query(func.count(Ticket.id)).filter(Ticket.status == "closed").scalar() or 0
    critical = db.query(func.count(Ticket.id)).filter(Ticket.priority == "critical").scalar() or 0

    return DashboardStats(
        total_tickets=total,
        open_tickets=open_count + in_progress,
        resolved_tickets=resolved,
        critical_tickets=critical,
        tickets_by_status={
            "open": open_count,
            "in_progress": in_progress,
            "resolved": resolved,
            "closed": closed,
        },
    )
