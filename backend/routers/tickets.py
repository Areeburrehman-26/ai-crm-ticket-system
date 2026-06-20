from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from auth.jwt import get_current_user
from database import get_db
from models.comment import Comment
from models.customer import Customer
from models.ticket import Ticket
from models.user import User
from schemas.ticket import (
    AssignUpdate,
    CommentCreate,
    CommentResponse,
    StatusUpdate,
    TicketCreate,
    TicketDetailResponse,
    TicketListItem,
    TicketUpdate,
)
from services import gemini_service, telegram_service

router = APIRouter(prefix="/tickets", tags=["tickets"])

VALID_STATUSES = {"open", "in_progress", "resolved", "closed"}
VALID_PRIORITIES = {"low", "medium", "high", "critical"}


def _ticket_list_item(ticket: Ticket) -> TicketListItem:
    return TicketListItem(
        id=ticket.id,
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        priority=ticket.priority,
        category=ticket.category,
        sentiment=ticket.sentiment,
        customer_id=ticket.customer_id,
        customer_name=ticket.customer.full_name if ticket.customer else "",
        assigned_agent_id=ticket.assigned_agent_id,
        assigned_agent_name=ticket.assigned_agent.full_name if ticket.assigned_agent else None,
        created_at=ticket.created_at,
    )


def _ticket_detail(ticket: Ticket) -> TicketDetailResponse:
    comments = [
        CommentResponse(
            id=c.id,
            ticket_id=c.ticket_id,
            user_id=c.user_id,
            user_name=c.user.full_name if c.user else "Unknown",
            body=c.body,
            created_at=c.created_at,
        )
        for c in ticket.comments
    ]
    return TicketDetailResponse(
        id=ticket.id,
        title=ticket.title,
        description=ticket.description,
        status=ticket.status,
        priority=ticket.priority,
        category=ticket.category,
        sentiment=ticket.sentiment,
        ai_summary=ticket.ai_summary,
        customer_id=ticket.customer_id,
        customer_name=ticket.customer.full_name if ticket.customer else "",
        assigned_agent_id=ticket.assigned_agent_id,
        assigned_agent_name=ticket.assigned_agent.full_name if ticket.assigned_agent else None,
        created_at=ticket.created_at,
        resolved_at=ticket.resolved_at,
        comments=comments,
    )


def _handle_resolved(ticket: Ticket, db: Session) -> None:
    """Generate AI summary and send Telegram when ticket is resolved."""
    comment_bodies = [c.body for c in ticket.comments]
    ticket.ai_summary = gemini_service.generate_summary(ticket.title, ticket.description, comment_bodies)
    ticket.resolved_at = datetime.utcnow()
    db.commit()
    telegram_service.notify_ticket_resolved(ticket.id, ticket.title)


@router.get("", response_model=List[TicketListItem])
def list_tickets(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = db.query(Ticket).options(joinedload(Ticket.customer), joinedload(Ticket.assigned_agent))
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if search:
        term = f"%{search}%"
        query = query.filter((Ticket.title.ilike(term)) | (Ticket.description.ilike(term)))
    tickets = query.order_by(Ticket.created_at.desc()).all()
    return [_ticket_list_item(t) for t in tickets]


@router.get("/{ticket_id}", response_model=TicketDetailResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_agent),
            joinedload(Ticket.comments).joinedload(Comment.user),
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return _ticket_detail(ticket)


@router.post("", response_model=TicketDetailResponse, status_code=status.HTTP_201_CREATED)
def create_ticket(
    data: TicketCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if data.priority not in VALID_PRIORITIES:
        raise HTTPException(status_code=400, detail="Invalid priority")
    customer = db.query(Customer).filter(Customer.id == data.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    ticket = Ticket(
        title=data.title,
        description=data.description,
        customer_id=data.customer_id,
        priority=data.priority,
        assigned_agent_id=data.assigned_agent_id,
        status="open",
        category="general",
        sentiment="neutral",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    # AI categorization and sentiment
    ai_result = gemini_service.categorize_and_sentiment(ticket.title, ticket.description)
    ticket.category = ai_result["category"]
    ticket.sentiment = ai_result["sentiment"]
    db.commit()

    # Telegram notifications
    telegram_service.notify_new_ticket(ticket.id, ticket.title, ticket.priority)
    if ticket.priority == "critical":
        telegram_service.notify_critical_ticket(ticket.id, ticket.title)

    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_agent),
            joinedload(Ticket.comments).joinedload(Comment.user),
        )
        .filter(Ticket.id == ticket.id)
        .first()
    )
    return _ticket_detail(ticket)


@router.put("/{ticket_id}", response_model=TicketDetailResponse)
def update_ticket(
    ticket_id: int,
    data: TicketUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_agent),
            joinedload(Ticket.comments).joinedload(Comment.user),
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    old_status = ticket.status
    old_priority = ticket.priority
    updates = data.model_dump(exclude_unset=True)
    if "status" in updates and updates["status"] not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    if "priority" in updates and updates["priority"] not in VALID_PRIORITIES:
        raise HTTPException(status_code=400, detail="Invalid priority")

    for key, value in updates.items():
        setattr(ticket, key, value)
    db.commit()

    if ticket.priority == "critical" and old_priority != "critical":
        telegram_service.notify_critical_ticket(ticket.id, ticket.title)
    if ticket.status == "resolved" and old_status != "resolved":
        _handle_resolved(ticket, db)

    db.refresh(ticket)
    return _ticket_detail(ticket)


@router.patch("/{ticket_id}/assign", response_model=TicketDetailResponse)
def assign_ticket(
    ticket_id: int,
    data: AssignUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_agent),
            joinedload(Ticket.comments).joinedload(Comment.user),
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if data.assigned_agent_id:
        agent = db.query(User).filter(User.id == data.assigned_agent_id).first()
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")
    ticket.assigned_agent_id = data.assigned_agent_id
    db.commit()
    db.refresh(ticket)
    return _ticket_detail(ticket)


@router.patch("/{ticket_id}/status", response_model=TicketDetailResponse)
def update_status(
    ticket_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    if data.status not in VALID_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid status")
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_agent),
            joinedload(Ticket.comments).joinedload(Comment.user),
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    old_status = ticket.status
    ticket.status = data.status
    db.commit()

    if ticket.status == "resolved" and old_status != "resolved":
        _handle_resolved(ticket, db)

    db.refresh(ticket)
    return _ticket_detail(ticket)


@router.post("/{ticket_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def add_comment(
    ticket_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    comment = Comment(ticket_id=ticket_id, user_id=current_user.id, body=data.body)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return CommentResponse(
        id=comment.id,
        ticket_id=comment.ticket_id,
        user_id=comment.user_id,
        user_name=current_user.full_name,
        body=comment.body,
        created_at=comment.created_at,
    )
