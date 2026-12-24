#app/agent/schemas.py

from typing import Literal
from pydantic import BaseModel, Field

class Classification(BaseModel):
    category: Literal["refund_request", "order_status", "damaged_item", "billing", "account", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(description="A brief summary of the customer's issue.")


class Decision(BaseModel):
    action: Literal["respond", "ask_follow_up", "refund", "escalate"]
    reply: str = Field(description="The reply to send to the customer, if applicable.")
    order_id: int | None = Field(None,description="Order the ticket is about, if known.")
    amount_cents: int | None = Field(None,description="Refund Amount in Cents.")
    reason: str = Field(description="Why you chose this action, for the audit log.")

