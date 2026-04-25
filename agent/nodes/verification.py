import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from agent.state import AgentState
from config.settings import settings
from models.schemas import VerificationResult

_SYSTEM_PROMPT = """\
You are a quality-assurance reviewer for customer service emails.
Check the draft response against:
1. Factual accuracy — do all order details match the retrieved database records?
2. Completeness — does it address the customer's specific issue?
3. Tone — is it empathetic and professional?
4. No hallucination — are any order numbers, dates, amounts, or tracking numbers invented?

Return approved=True only if the response passes all checks.
List every specific problem in the issues field when approved=False.
"""


def verification_node(state: AgentState) -> dict:
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    ).with_structured_output(VerificationResult)

    payload = f"""
ORIGINAL CUSTOMER EMAIL:
{state['raw_email']}

ORDER DATA FROM DATABASE:
{json.dumps(state.get('order_details'), indent=2, default=str)}

DRAFT RESPONSE TO VERIFY:
{state['draft_response']}
"""

    result: VerificationResult = llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=payload),
        ]
    )

    updates: dict = {
        "verification": result,
        "retry_count": state.get("retry_count", 0) + 1,
    }
    if result.approved:
        updates["final_response"] = (
            result.corrected_response or state["draft_response"]
        )
    return updates
