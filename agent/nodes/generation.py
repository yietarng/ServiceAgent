import json

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from agent.state import AgentState
from config.settings import settings

_SYSTEM_PROMPT = """\
You are a professional customer service agent. Write a helpful, empathetic,
and accurate email response. Use the order and customer data provided —
never invent order details, tracking numbers, or dates.
Sign off as "Customer Support Team".
"""


def generation_node(state: AgentState) -> dict:
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.llm_temperature,
        api_key=settings.openai_api_key,
    )

    context_block = f"""
CUSTOMER EMAIL:
{state['raw_email']}

EMAIL ANALYSIS:
{state['analysis'].model_dump_json(indent=2)}

ORDER DETAILS:
{json.dumps(state.get('order_details'), indent=2, default=str)}

CUSTOMER HISTORY:
{json.dumps(state.get('customer_history'), indent=2, default=str)}

DATABASE ERRORS (if any):
{state.get('retrieval_error') or 'None'}
"""

    # On retry, append the rejected draft and specific issues to fix
    if state.get("draft_response") and state.get("verification"):
        failed_issues = "\n".join(state["verification"].issues)
        context_block += f"""

PREVIOUS DRAFT (rejected — fix ALL issues listed below before rewriting):
{state['draft_response']}

ISSUES TO FIX:
{failed_issues}
"""

    response = llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=context_block),
        ]
    )
    return {"draft_response": response.content}
