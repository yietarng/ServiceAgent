from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from agent.state import AgentState
from config.settings import settings
from models.schemas import EmailAnalysis

_SYSTEM_PROMPT = """\
You are a customer service email analyst. Extract structured information from
the customer's email. Be precise — especially when identifying order numbers,
which always follow the pattern ORD-YYYYMMDD-NNNN (e.g. ORD-20240310-0001).
Extract the sender's email address from the "From:" header if present.
"""


def analysis_node(state: AgentState) -> dict:
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=0.0,
        api_key=settings.openai_api_key,
    ).with_structured_output(EmailAnalysis)

    result: EmailAnalysis = llm.invoke(
        [
            SystemMessage(content=_SYSTEM_PROMPT),
            HumanMessage(content=state["raw_email"]),
        ]
    )
    return {"analysis": result}
