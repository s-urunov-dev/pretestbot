"""Admin dashboard endpoints"""
from typing import List, Dict
from fastapi import APIRouter, Depends, Query, status, HTTPException
from datetime import datetime, timedelta

from bot.database.models.user import User, UserType
from bot.database.models.payment import Transaction, PaymentStatus, UserWallet
from bot.database.models.chat import SupportTicket, TicketStatus, OperatorQueue
from bot.database.models.operator import OperatorProfile, OperatorReview
from bot.utils.dependencies import get_admin_user, get_grand_user
from bot.api.schemas import UserRead

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/statistics")
async def get_statistics(admin: User = Depends(get_admin_user)):
    """Get platform statistics"""
    users = await User.all(limit=10000)
    user_stats = {}
    for user in users:
        user_type = str(user.type)
        user_stats[user_type] = user_stats.get(user_type, 0) + 1

    # Count active tickets
    open_tickets = await SupportTicket.filter(status=TicketStatus.open)
    in_progress = await SupportTicket.filter(status=TicketStatus.in_progress)
    active_tickets = len(open_tickets) + len(in_progress)

    # Count completed transactions
    completed_txns = await Transaction.filter(status=PaymentStatus.completed)
    total_revenue = sum([t.amount for t in completed_txns]) if completed_txns else 0

    # Get average operator rating
    operators = await OperatorProfile.all(limit=10000)
    avg_rating = sum([op.rating for op in operators]) / len(operators) if operators else 0

    return {
        "users_by_type": user_stats,
        "active_tickets": active_tickets,
        "total_revenue": float(total_revenue),
        "average_operator_rating": float(avg_rating),
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/users", response_model=List[UserRead])
async def admin_get_all_users(
    admin: User = Depends(get_admin_user),
    user_type: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get all users"""
    if user_type:
        users = await User.filter(type=user_type)
    else:
        users = await User.all(offset=skip, limit=limit)

    return users[skip:skip+limit]

@router.put("/users/{user_id}/type")
async def change_user_type(
    user_id: int,
    new_type: UserType,
    admin: User = Depends(get_admin_user)
):
    """Change user type"""
    user = await User.get(id=user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    await user.update(type=new_type)
    return {"detail": f"User type changed to {new_type}"}

@router.put("/users/{user_id}/status")
async def toggle_user_status(
    user_id: int,
    is_active: bool,
    admin: User = Depends(get_admin_user)
):
    """Activate/deactivate user"""
    user = await User.get(id=user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    await user.update(is_active=is_active)

    return {"detail": f"User {'activated' if is_active else 'deactivated'}"}

@router.get("/operators", response_model=List[Dict])
async def get_operators_stats(admin: User = Depends(get_admin_user)):
    """Get operators with statistics"""
    operators = await User.filter(type=UserType.operator)

    result = []
    for op in operators:
        profile = await OperatorProfile.get(operator_id=op.id)
        queue = await OperatorQueue.get(operator_id=op.id)

        result.append({
            "id": op.id,
            "name": op.full_name,
            "username": op.username,
            "rating": profile.rating if profile else 0,
            "total_clients": profile.total_clients if profile else 0,
            "completed_sessions": profile.completed_sessions if profile else 0,
            "is_available": queue.is_available if queue else False,
            "active_tickets": queue.active_tickets_count if queue else 0
        })

    return result

@router.get("/tickets/summary")
async def get_tickets_summary(admin: User = Depends(get_admin_user)):
    """Get ticket statistics"""
    all_tickets = await SupportTicket.all(limit=10000)

    # Count by status
    status_stats = {}
    for ticket in all_tickets:
        status_str = str(ticket.status)
        status_stats[status_str] = status_stats.get(status_str, 0) + 1

    # Average resolution time
    closed_tickets = [t for t in all_tickets if t.closed_at is not None]

    if closed_tickets:
        avg_resolution_time = sum([
            (t.closed_at - t.created_at).total_seconds() for t in closed_tickets
        ]) / len(closed_tickets) / 3600  # Convert to hours
    else:
        avg_resolution_time = 0

    return {
        "status_distribution": status_stats,
        "average_resolution_time_hours": avg_resolution_time,
        "total_tickets": len(all_tickets)
    }

@router.get("/grand/full-statistics")
async def get_grand_statistics(
    grand: User = Depends(get_grand_user),
    days: int = Query(30, ge=1, le=365)
):
    """Get comprehensive statistics for grand users"""
    start_date = datetime.utcnow() - timedelta(days=days)

    # User growth
    all_users = await User.all(limit=10000)
    new_users = len([u for u in all_users if u.joined_at >= start_date])

    # Revenue
    all_transactions = await Transaction.filter(status=PaymentStatus.completed)
    revenue_txns = [t for t in all_transactions if t.created_at >= start_date]
    total_revenue = sum([t.amount for t in revenue_txns]) if revenue_txns else 0

    # Operator performance
    operators = await User.filter(type=UserType.operator)
    top_operators_list = []

    for op in operators:
        profile = await OperatorProfile.get(operator_id=op.id)
        if profile:
            top_operators_list.append({
                "name": op.full_name,
                "rating": profile.rating,
                "clients": profile.total_clients
            })

    top_operators = sorted(top_operators_list, key=lambda x: x['rating'], reverse=True)[:10]

    # User stats by type
    user_stats = {}
    for user in all_users:
        user_type = str(user.type)
        user_stats[user_type] = user_stats.get(user_type, 0) + 1

    return {
        "period_days": days,
        "new_users": new_users,
        "revenue": float(total_revenue),
        "top_operators": top_operators,
        "user_stats": user_stats
    }
