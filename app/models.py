#app/models.py
from datetime import datetime, timezone
from enum import StrEnum

from sqlalchemy import Column, Integer, Numeric, String, DateTime, ForeignKey, JSON, Text
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import DeclarativeBase, relationship, mapped_column, Mapped

from decimal import Decimal


class Base(DeclarativeBase):
    pass


def str_enum(enum_cls):
    # Store the enum's value ("delivered"), not its name ("DELIVERED").
    return SqlEnum(
        enum_cls,
        native_enum=False,
        length=30,
        values_callable=lambda e: [m.value for m in e],
    )


class OrderStatus(StrEnum):
    PLACED = "placed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"

class TicketStatus(StrEnum):
    OPEN = "open"
    AWAITING_APPROVAL = "awaiting_approval"
    INFO_REQUIRED = "info_required"
    RESOLVED = "resolved"
    ESCALATED = "escalated"

class ApprovalStatus(StrEnum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING = "pending"


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    tier: Mapped[str] = mapped_column(String(20), nullable=False, default="standard")


class Orders(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    customer_id: Mapped[int] = mapped_column(Integer, ForeignKey("customers.id"), nullable=False)
    item: Mapped[str] = mapped_column(String(200), nullable=False)
    amount_cents: Mapped[Decimal] = mapped_column(Numeric(12, 6), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(str_enum(OrderStatus), nullable=False, default=OrderStatus.PLACED)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    delivered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    customer: Mapped["Customer"] = relationship("Customer", backref="orders")