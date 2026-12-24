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

@tool
async def get_order(order_id: int) -> dict:
    """Get order details by order ID."""
    async with SessionLocal() as db:
        stmt = select(Orders).where(Orders.id == order_id)
        result = await db.execute(stmt)
        order = result.scalar_one_or_none()
        if order:
            return _order_dict(order)
        else:
            return {"found": "False"}


async def issue_refund(order_id: int, amount_cents: int, approval_id: int) -> dict:
    """
    Issue a refund for a given order ID. Not a tool:
    only execute_refund node calls this function.
    
    Idempotent: if the order is already refunded, it will not create a new refund entry.
       
    """
    async with SessionLocal() as db:
        # return existing refund if it exists
        stmt = select(Refunds).where(Refunds.order_id == order_id)
        result = await db.execute(stmt)
        existing_refund = result.scalar_one_or_none()
        if existing_refund:
            return {"refund_id": existing_refund.id, "already_refunded": True}
        # lock order row to prevent race conditions, so that two concurrent refund requests don't create two refunds for the same order
        stmt = select(Orders).where(Orders.id == order_id).with_for_update()
        result = await db.execute(stmt)
        order = result.scalar_one_or_none()
        if not order:
            raise ValueError(f"Order with ID {order_id} not found")
        if order.status == OrderStatus.REFUNDED:
            raise ValueError(f"Order with ID {order_id} is already refunded")
        if order.amount_cents < amount_cents: # check refund amount
            raise ValueError(f"Refund amount exceeds order amount")

        # create refund entry
        refund = Refunds(order_id=order_id, amount_cents=amount_cents, approval_id=approval_id)
        db.add(refund)
        # update order status to refunded
        order.status = OrderStatus.REFUNDED
        try:
            await db.commit()
        except IntegrityError as e:
            await db.rollback()
            existing = await db.scalar(select(Refunds).where(Refunds.approval_id == approval_id))
            return {"refund_id": existing.id, "already_done": True}
        return {"refund_id": refund.id, "already_done": False}
    