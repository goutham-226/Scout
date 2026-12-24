#app/agent/tools.py

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db import SessionLocal
from app.models import Customer, Orders, Tickets, Approvals, OrderStatus, Refunds


def _order_dict(order: Orders) -> dict:
    return {
        "id": order.id,
        "customer_id": order.customer_id,
        "item": order.item,
        "amount_cents": order.amount_cents,
        "status": order.status.value,
        "created_at": order.created_at.isoformat(),
        "delivered_at": order.delivered_at.isoformat() if order.delivered_at else None,
    }


@tool
async def get_customer(email: str) -> dict:
    """Get customer details by email."""
    async with SessionLocal() as db:
        stmt = select(Customer).where(Customer.email == email)
        result = await db.execute(stmt)
        customer = result.scalar_one_or_none()
        if customer:
            return {
                "found": "True",
                "id": customer.id,
                "name": customer.name,
                "tier": customer.tier,
            }
        else:
            return {"found": "False"}

@tool
async def list_orders(customer_id: int) -> list[dict]:
    """List all orders for a given customer ID."""
    async with SessionLocal() as db:
        stmt = select(Orders).where(Orders.customer_id == customer_id)
        result = await db.execute(stmt)
        orders = result.scalars().all()
        return [_order_dict(order) for order in orders]
