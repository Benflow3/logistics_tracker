import uuid
from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import UUID, DateTime, ForeignKey, String
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base


class UserRole(StrEnum):
    CUSTOMER = "customer"
    DRIVER = "driver"
    DISPATCHER = "dispatcher"


class OrderStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    IN_ROUTE = "in_route"
    DELIVERED = "delivered"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(
        String(225), unique=True, nullable=False, index=True
    )
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        SQLEnum(
            UserRole,
            values_callable= lambda enum: [member.value for member in enum]
        ),
        default=UserRole.CUSTOMER,
        nullable=False,
    )
    customer_orders: Mapped[list["Order"]] = relationship(
        "Order", foreign_keys="[Order.customer_id]", back_populates="customer"
    )
    driver_orders: Mapped[list["Order"]] = relationship(
        "Order", foreign_keys="[Order.driver_id]", back_populates="driver"
    )


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    customer_id: Mapped[uuid.UUID] = mapped_column(
        UUID, ForeignKey("users.id"), nullable=False
    )
    driver_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID, ForeignKey("users.id"), nullable=True
    )

    pickup_address: Mapped[str] = mapped_column(String(500), nullable=False)
    dropoff_address: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        SQLEnum(
            OrderStatus,
            values_callable= lambda enum: [member.value for member in enum]
        ),
        nullable=False,
        default=OrderStatus.PENDING,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(UTC)
    )

    customer: Mapped[User] = relationship(
        "User", foreign_keys=[customer_id], back_populates="customer_orders"
    )
    driver: Mapped[User] = relationship(
        "User", foreign_keys=[driver_id], back_populates="driver_orders"
    )
