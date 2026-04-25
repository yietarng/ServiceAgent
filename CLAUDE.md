# ServiceAgent — LangGraph Customer Service Email Agent

## Project Overview

ReAct-style LangGraph agent that reads a customer service email, queries a
MySQL purchase database, generates a reply, and self-verifies before sending.
Built with OpenAI GPT-4o and LangGraph StateGraph.

## Architecture

```
analysis_node → retrieval_node → generation_node → verification_node
                                        ↑                   │
                                        └─── retry (≤2×) ───┘
                                                            │
                                                           END
```

### Node Responsibilities

| Node         | LLM? | DB? | Reads from state                          | Writes to state                                          |
|--------------|------|-----|-------------------------------------------|----------------------------------------------------------|
| analysis     | Yes  | No  | `raw_email`                               | `analysis`                                               |
| retrieval    | No   | Yes | `analysis`                                | `order_details`, `customer_history`, `retrieval_error`   |
| generation   | Yes  | No  | all above + `verification` (on retry)     | `draft_response`                                         |
| verification | Yes  | No  | `draft_response`, `order_details`         | `verification`, `retry_count`, `final_response`          |

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — fill in OPENAI_API_KEY, DB_USER, DB_PASSWORD
```

### 3. Create the MySQL database

```bash
mysql -u root -p < db/schema.sql
mysql -u root -p service_agent < db/seed_data.sql
```

Create a least-privilege MySQL user (recommended):

```sql
CREATE USER 'agent_user'@'localhost' IDENTIFIED BY 'secret';
GRANT SELECT ON service_agent.* TO 'agent_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4. Run the agent

```bash
python main.py
```

## Key Files

| File | Purpose |
|---|---|
| `agent/state.py` | Single source of truth for all LangGraph state fields |
| `agent/graph.py` | Graph topology and conditional retry edge logic |
| `agent/nodes/analysis.py` | Email Analysis Node — LLM structured extraction |
| `agent/nodes/retrieval.py` | Retrieval Node — deterministic DB lookup |
| `agent/nodes/generation.py` | Response Generation Node — LLM email draft |
| `agent/nodes/verification.py` | Verification Node — LLM quality check |
| `agent/tools/db_tools.py` | `@tool`-decorated MySQL query functions |
| `models/schemas.py` | Pydantic models for structured LLM output |
| `config/settings.py` | All env vars loaded via pydantic-settings |
| `db/schema.sql` | Full MySQL DDL (5 tables) |
| `db/seed_data.sql` | Development sample data (3 customers, 4 orders) |

## Database Schema

Five tables:

- **customers** — email, name, phone, loyalty tier
- **products** — SKU, name, price, stock, category
- **orders** — order number, status enum, tracking, shipping address
- **order_items** — normalized line items with price snapshot
- **support_interactions** — prior contact history with issue type and resolution

Order status lifecycle: `pending → confirmed → processing → shipped → delivered → cancelled → refund_requested → refunded`

## Design Decisions

### Deterministic retrieval (no LLM tool-use in retrieval_node)
The retrieval step calls database tools directly — no LLM involved. The analysis node already extracted the order number; using it to query the DB requires no reasoning. LLM tool-use is reserved for steps where inference is needed.

### Retry cap at MAX_VERIFICATION_RETRIES=2
Each retry costs two LLM calls (generation + verification). At 2 retries, worst case is 6 total LLM calls. The `retry_count` field in state is the guard — the conditional edge forces `END` once the cap is reached, returning the best available draft.

### Structured output via `.with_structured_output()`
Both `analysis_node` and `verification_node` use `.with_structured_output(Model)` on `ChatOpenAI`. This uses OpenAI function-calling internally and returns a validated Pydantic instance — no manual JSON parsing or error-prone string extraction.

### `json.dumps(..., default=str)` for DB rows
MySQL returns `datetime`, `Decimal`, and `date` objects that are not JSON-serializable. Passing `default=str` to `json.dumps` converts them to strings before injecting into LLM prompts.

## Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `OPENAI_API_KEY` | Yes | — | OpenAI API key |
| `DB_HOST` | No | `localhost` | MySQL host |
| `DB_PORT` | No | `3306` | MySQL port |
| `DB_NAME` | No | `service_agent` | Database name |
| `DB_USER` | Yes | — | MySQL username |
| `DB_PASSWORD` | Yes | — | MySQL password |
| `MAX_VERIFICATION_RETRIES` | No | `2` | Max generation retry attempts |
| `LLM_MODEL` | No | `gpt-4o` | OpenAI model name |
| `LLM_TEMPERATURE` | No | `0.2` | Generation temperature (0–1) |

## Adding New Issue Types

1. Add the new literal to `models/schemas.py` → `EmailAnalysis.issue_type`
2. Update the generation node system prompt in `agent/nodes/generation.py` with handling guidance
3. Add a new DB tool in `agent/tools/db_tools.py` if additional data is needed
4. Re-run `python main.py` with a sample email for the new issue type to verify
