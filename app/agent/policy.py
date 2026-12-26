#app/agent/apply_policy

from app.agent.schemas import Decision
from datetime import datetime


ESCALATION_REPLY = (
    "Thanks for your patience. A senior support specialist will review "
    "your request and reply within one business day."
)


def apply_policy(
        decision: Decision,
        order: dict | None,
        customer_id: int,
        category: str,
        now: datetime,
        limit_cents: int,
        withdrawal_days: int = 14,
        Warranty_days: int = 700,
) -> Decision:
    """
    Check refund policy, and return decision.
    """
    # policy only guards refund
    if decision.action != 'refund':
        return decision

    problems: list[str] # list of strings to check and collect problems


    # check 1 if order is not none and order[found] is true
    if order is None:
        problems.append("Order not found.")

    elif order['found'] == False:
        problems.append("Order not found.")


    #check 2: check if order belongs to the same customer
    if order["customer_id"] != customer_id:
        problems.append("Order does not belong to the customer.")

    #check 3: check order status
    if order["status"] != "delivered":
        problems.append(f"Order is already {order['status']}")

    #check 4: check refund amt > 0
    if decision.amount_cents <= 0:
        problems.append("Refund amount not mentioned.")

    #check 5: check if refund amount exceeds order amount
    if order["amount_cents"] < decision.amount_cents :
        problems.append("Order amount is less than refund amount.")


    #check 6: check if refund amount is above limit
    if decision.amount_cents > limit_cents:
        problems.append("Refund amount above limit.")

    #check 7: Refund Window

    days_since_delivery = (now - order["delivered_at"]).days

    if category == "damaged_item" and days_since_delivery >= Warranty_days:
        problems.append("Warranty Days exceeded.")

    elif days_since_delivery >= withdrawal_days:
        problems.append("Withdrawal days exceeded.")


    # if policy is matched.
    if not problems:
        return decision

    return decision.model_copy(update={
        "action": "escalate",
        "reply": ESCALATION_REPLY,
        "reason": f"{decision.reason} | policy: {'; '.join(problems)}",
    })