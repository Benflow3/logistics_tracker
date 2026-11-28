from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from src.core.dependencies import require_role
from src.db.base import get_db_session
from src.db.models import Order, OrderStatus, User, UserRole
from src.db.schemas import OrderRequest, OrderResponse

orders_router = APIRouter(prefix="/api/v1/orders", tags=["Orders"])


@orders_router.post(
    "/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED
)
async def create_order(
    payload: OrderRequest,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_role(UserRole.CUSTOMER)),
):
    new_order = Order(
        customer_id=current_user.id,
        pickup_address=payload.pickup_address,
        dropoff_address=payload.dropoff_address,
        status=OrderStatus.PENDING,
    )

    db.add(new_order)
    await db.commit()
    await db.refresh(new_order)
    return new_order


@orders_router.get("/available", response_model=list[OrderResponse])
async def get_available_orders(
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_role(UserRole.DRIVER)),
):
    result = await db.execute(select(Order).where(Order.status == OrderStatus.PENDING))
    return result.scalars().all()


@orders_router.patch("/{order_id}/accept", response_model=OrderResponse)
async def accept_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_role(UserRole.DRIVER)),
):
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalars().first()

    if not order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Order not found"
        )
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not longer available",
        )
    order.driver_id = current_user.id
    order.status = OrderStatus.ACCEPTED
    await db.commit()
    await db.refresh(order)
    return order


@orders_router.patch("/{order_id}/pickup", response_model=OrderResponse)
async def pickup_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_role(UserRole.DRIVER)),
):
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalars().first()
    if not order or order.driver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this order",
        )
    if order.status != OrderStatus.ACCEPTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must be accepted first",
        )
    order.status = OrderStatus.IN_ROUTE
    await db.commit()
    await db.refresh(order)
    return order


@orders_router.patch("/{order_id}/deliver", response_model=OrderResponse)
async def deliver_order(
    order_id: UUID,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(require_role(UserRole.DRIVER)),
):
    result = await db.execute(select(Order).where(Order.id == order_id))
    order = result.scalars().first()
    if not order or order.driver_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized for this order",
        )
    if order.status != OrderStatus.IN_ROUTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must be in route first",
        )
    order.status = OrderStatus.DELIVERED
    await db.commit()
    await db.refresh(order)
    return order
