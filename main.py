from agent.graph import email_agent
from agent.state import AgentState


def run(raw_email: str) -> str:
    initial_state: AgentState = {
        "raw_email": raw_email,
        "analysis": None,
        "order_details": None,
        "customer_history": None,
        "retrieval_error": None,
        "draft_response": None,
        "verification": None,
        "retry_count": 0,
        "final_response": None,
    }
    final_state = email_agent.invoke(initial_state)
    return final_state.get("final_response") or final_state.get("draft_response", "")


if __name__ == "__main__":
    sample_email = """\
From: alice@example.com
Subject: Where is my order?

Hi, I placed order ORD-20240310-0001 a week ago and still haven't received
my wireless headphones. The tracking shows it shipped but nothing has arrived.
Can you please help?

Thanks,
Alice
"""
    result = run(sample_email)
    print("=== FINAL RESPONSE ===")
    print(result)
