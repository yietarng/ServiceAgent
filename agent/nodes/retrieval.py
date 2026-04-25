from agent.state import AgentState
from agent.tools.db_tools import (
    get_customer_history,
    get_order_by_order_number,
    get_orders_by_customer_email,
)


def retrieval_node(state: AgentState) -> dict:
    analysis = state["analysis"]
    updates: dict = {
        "order_details": None,
        "customer_history": None,
        "retrieval_error": None,
    }
    try:
        if analysis.order_id:
            updates["order_details"] = get_order_by_order_number.invoke(
                {"order_number": analysis.order_id}
            )

        if analysis.customer_email:
            history = get_customer_history.invoke(
                {"customer_email": analysis.customer_email}
            )
            updates["customer_history"] = history

            # Fallback: if no order found by number, use most recent order
            if not updates["order_details"] and history.get("customer"):
                recent = get_orders_by_customer_email.invoke(
                    {"customer_email": analysis.customer_email}
                )
                updates["order_details"] = recent[0] if recent else None

    except Exception as exc:
        updates["retrieval_error"] = str(exc)

    return updates
