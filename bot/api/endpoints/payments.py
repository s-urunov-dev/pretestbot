"""Payment transaction endpoints"""
from typing import List
from fastapi import APIRouter, HTTPException, Query, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlmodel import Session

from bot.database.models.payment import Transaction, UserWallet, PaymentStatus
from bot.database.models.user import User
from bot.database.db import get_async_session
from bot.utils.dependencies import get_current_user, get_admin_user
from bot.api.schemas import TransactionRead, TransactionCreate, UserWalletRead
import time

router = APIRouter(prefix="/payments", tags=["payments"])

@router.get("/transactions", response_model=List[TransactionRead])
async def get_user_transactions(
    current_user: User = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    session: AsyncSession = Depends(get_async_session)
):
    """Get current user's transactions"""
    result = await session.execute(
        select(Transaction)
        .where(Transaction.user_id == current_user.id)
        .offset(skip)
        .limit(limit)
        .order_by(Transaction.created_at.desc())
    )
    transactions = result.scalars().all()
    return transactions

@router.get("/transactions/{transaction_id}", response_model=TransactionRead)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get specific transaction"""
    result = await session.execute(
        select(Transaction).where(
            (Transaction.id == transaction_id) &
            (Transaction.user_id == current_user.id)
        )
    )
    transaction = result.scalar_one_or_none()
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    return transaction

@router.post("/deposit", response_model=TransactionRead)
async def create_deposit(
    deposit_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Create deposit transaction"""
    if deposit_data.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )

    transaction = Transaction(
        user_id=current_user.id,
        amount=deposit_data.amount,
        currency=deposit_data.currency,
        payment_method=deposit_data.payment_method,
        status=PaymentStatus.pending,
        transaction_id=f"TXN-{current_user.id}-{int(time.time())}",
        description=deposit_data.description or "Deposit"
    )
    session.add(transaction)
    await session.commit()
    await session.refresh(transaction)
    return transaction

@router.get("/wallet", response_model=UserWalletRead)
async def get_wallet(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Get user wallet balance"""
    result = await session.execute(
        select(UserWallet).where(UserWallet.user_id == current_user.id)
    )
    wallet = result.scalar_one_or_none()

    if not wallet:
        wallet = UserWallet(user_id=current_user.id)
        session.add(wallet)
        await session.commit()
        await session.refresh(wallet)

    return wallet

@router.get("/transactions/admin", response_model=List[TransactionRead])
async def admin_get_all_transactions(
    admin: User = Depends(get_admin_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status_filter: str = Query(None),
    session: AsyncSession = Depends(get_async_session)
):
    """Admin: Get all transactions"""
    query = select(Transaction)
    if status_filter:
        query = query.where(Transaction.status == status_filter)

    result = await session.execute(
        query.offset(skip).limit(limit).order_by(Transaction.created_at.desc())
    )
    transactions = result.scalars().all()
    return transactions

@router.put("/transactions/{transaction_id}/status")
async def update_transaction_status(
    transaction_id: int,
    new_status: str,
    admin: User = Depends(get_admin_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Admin/Operator: Update transaction status (for cash payments, manual verification)"""
    from datetime import datetime

    result = await session.execute(
        select(Transaction).where(Transaction.id == transaction_id)
    )
    transaction = result.scalar_one_or_none()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    # Validate status
    try:
        status_enum = PaymentStatus(new_status)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {[s.value for s in PaymentStatus]}"
        )

    old_status = transaction.status
    transaction.status = status_enum

    if status_enum == PaymentStatus.completed:
        transaction.completed_at = datetime.utcnow()
        # Update wallet when payment is completed
        wallet_result = await session.execute(
            select(UserWallet).where(UserWallet.user_id == transaction.user_id)
        )
        wallet = wallet_result.scalar_one_or_none()

        if wallet:
            wallet.balance += transaction.amount
            wallet.total_deposited += transaction.amount
            wallet.updated_at = datetime.utcnow()

    await session.commit()
    await session.refresh(transaction)

    return {
        "detail": f"Transaction status updated from {old_status} to {new_status}",
        "transaction": transaction
    }

@router.post("/process-mock-payment")
async def process_mock_payment(
    amount: float,
    payment_method: str,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_async_session)
):
    """Process mock payment (for testing - simulates payment gateway)"""
    import time
    from datetime import datetime

    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )

    # Create transaction
    transaction = Transaction(
        user_id=current_user.id,
        amount=amount,
        currency="UZS",
        payment_method=payment_method,
        status=PaymentStatus.processing,
        transaction_id=f"MOCK-{current_user.id}-{int(time.time())}",
        description=f"Mock {payment_method} payment"
    )
    session.add(transaction)
    await session.flush()

    # Simulate payment processing
    if payment_method == "card":
        # Simulate successful card payment
        transaction.status = PaymentStatus.completed
        transaction.completed_at = datetime.utcnow()

        # Update wallet
        wallet_result = await session.execute(
            select(UserWallet).where(UserWallet.user_id == current_user.id)
        )
        wallet = wallet_result.scalar_one_or_none()

        if not wallet:
            wallet = UserWallet(user_id=current_user.id)
            session.add(wallet)

        wallet.balance += amount
        wallet.total_deposited += amount
        wallet.updated_at = datetime.utcnow()

    elif payment_method == "cash":
        # Cash payment requires manual verification
        transaction.status = PaymentStatus.pending
        transaction.payment_metadata = {
            "requires_manual_verification": True,
            "instructions": "Please contact admin to verify cash payment"
        }

    await session.commit()
    await session.refresh(transaction)

    return transaction
