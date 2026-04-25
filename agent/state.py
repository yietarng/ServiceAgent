from __future__ import annotations

from typing import Any, Optional, TypedDict

from models.schemas import EmailAnalysis, VerificationResult


class AgentState(TypedDict):
    # ── Input ──────────────────────────────────────────────────────────
    raw_email: str

    # ── Email Analysis Node output ─────────────────────────────────────
    analysis: Optional[EmailAnalysis]

    # ── Retrieval Node output ──────────────────────────────────────────
    order_details: Optional[dict[str, Any]]
    customer_history: Optional[list[dict[str, Any]]]
    retrieval_error: Optional[str]

    # ── Generation Node output ─────────────────────────────────────────
    draft_response: Optional[str]

    # ── Verification Node output ───────────────────────────────────────
    verification: Optional[VerificationResult]
    retry_count: int
    final_response: Optional[str]
