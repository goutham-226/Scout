#app/agent/state

from typing import TypedDict

class TicketState(TypedDict):
    #input fields
    ticket_id: int
    customer_email: str
    subject: str
    body: str

    #Filled by node.
    category: str
    urgency: str
    context: dict # {customer: {} , orders: []}
    decision: dict # Decision.model_dump()
    approval_id: int
    approval: dict # {"approved": bool, "reviewer": str, "note": str | None}
    refund: dict # {"refund_id": int, "already_done": str}
    final_reply: str
    status: str

