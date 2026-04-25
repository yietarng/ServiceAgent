from langgraph.graph import END, StateGraph

from agent.nodes.analysis import analysis_node
from agent.nodes.generation import generation_node
from agent.nodes.retrieval import retrieval_node
from agent.nodes.verification import verification_node
from agent.state import AgentState
from config.settings import settings


def _should_retry(state: AgentState) -> str:
    """Conditional edge: retry generation or accept the response."""
    verification = state.get("verification")
    retry_count = state.get("retry_count", 0)

    if verification and verification.approved:
        return "accept"
    if retry_count >= settings.max_verification_retries:
        return "accept"
    return "retry"


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("analysis", analysis_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("generation", generation_node)
    graph.add_node("verification", verification_node)

    graph.set_entry_point("analysis")
    graph.add_edge("analysis", "retrieval")
    graph.add_edge("retrieval", "generation")
    graph.add_edge("generation", "verification")

    graph.add_conditional_edges(
        "verification",
        _should_retry,
        {
            "retry": "generation",
            "accept": END,
        },
    )

    return graph.compile()


email_agent = build_graph()
