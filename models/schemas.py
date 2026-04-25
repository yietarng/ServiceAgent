from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class EmailAnalysis(BaseModel):
    """Structured parse of an inbound customer service email."""

    customer_email: Optional[str] = Field(
        None, description="Sender email address if detectable"
    )
    order_id: Optional[str] = Field(
        None, description="Order number mentioned (e.g. ORD-20240310-0001)"
    )
    issue_type: Literal[
        "late_delivery",
        "wrong_item",
        "refund_request",
        "order_status",
        "missing_item",
        "damaged_item",
        "cancellation",
        "general_inquiry",
        "other",
    ] = Field(..., description="Primary issue category")
    sentiment: Literal["positive", "neutral", "frustrated", "angry"] = Field(
        ..., description="Customer emotional tone"
    )
    urgency: Literal["low", "medium", "high"] = Field(
        ..., description="Urgency level"
    )
    summary: str = Field(
        ..., description="One-sentence summary of the customer's request"
    )
    key_entities: dict[str, str] = Field(
        default_factory=dict,
        description="Any other named entities: product name, dates, etc.",
    )


class VerificationResult(BaseModel):
    """Verdict from the verification node."""

    approved: bool = Field(
        ..., description="True if the response is ready to send"
    )
    issues: list[str] = Field(
        default_factory=list,
        description="List of problems found, empty if approved",
    )
    corrected_response: Optional[str] = Field(
        None, description="Corrected reply if approved is False"
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="0.0-1.0 confidence the response is accurate"
    )
