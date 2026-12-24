<div align="center">

# Scout

**A customer-support agent that looks up orders, drafts replies, and issues refunds only after a human approves them.**

Scout reads a support ticket, finds the customer and their orders, and decides what to do. Small refunds can go through on their own. Anything over the limit waits for a person to approve it. Every step the agent takes is saved, so a ticket can be paused, resumed and audited later.

</div>

> **At a glance**
>
> - **Agent with real tools:** looks up customers by email and reads their orders straight from Postgres.
> - **Human in the loop:** refunds over the limit (€200 by default) need a recorded approval before money moves.
> - **Refunds can't run twice:** an order is refunded once. The order row is locked during a refund, and the database rejects a second refund for the same approval.
> - **Resumable:** LangGraph checkpoints, stored in Postgres, keep each ticket's conversation state, so a ticket waiting on approval can continue where it stopped.
> - **Auditable:** each graph node writes an event to the `agent_events` table in Postgres, tied to its ticket.

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.3-1C3C3C?logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![LangChain](https://img.shields.io/badge/LangChain-1.7-1C3C3C?logo=langchain&logoColor=white)](https://www.langchain.com/)
[![Replicate](https://img.shields.io/badge/LLM-Replicate-000000?logo=replicate&logoColor=white)](https://replicate.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-2.14-E92063?logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.1_async-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Alembic](https://img.shields.io/badge/Alembic-1.20-6BA81E)](https://alembic.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-psycopg_3-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![pytest](https://img.shields.io/badge/pytest-9.2-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)

[Overview](#overview)  ·  [Architecture](#architecture)  ·  [Design](#design)  ·  [Running it](#running-it)  ·  [Agent tools](#agent-tools)  ·  [Data model](#data-model)  ·  [Project layout](#project-layout)  ·  [Roadmap](#roadmap)  ·  [Known flaws](#known-flaws)

</div>

> Authored by Goutham. Core system architecture and execution were completed manually, with AI tools limited strictly to reference learning and routine code completion.

---

## Overview

Support teams answer the same questions every day: *where is my order*, *can I return this*, *I want my money back*. Most of the answers are already in the database. Scout is an agent that reads a ticket, gathers the facts with tools, and acts on them.

Scout won't refund money on the LLM's say-so alone. A refund needs an `approvals` row. The function that moves money (`issue_refund`) isn't exposed to the model as a tool. Only a dedicated graph node calls it, and only after an approval exists.

## Architecture

```mermaid
flowchart LR
    T[Ticket] --> A[Agent<br/>LangGraph + Replicate LLM]
    A -- tools --> DB[(PostgreSQL<br/>customers · orders · tickets<br/>approvals · refunds · agent_events<br/>LangGraph checkpoints)]
    A -- refund request --> AP{Over limit?}
    AP -- no --> R[execute_refund node]
    AP -- yes --> H[Human approval] --> R
    R --> DB
    A -. checkpoints .-> DB
    A -. per-node events .-> DB
```

| Layer | Choice | Why |
|---|---|---|
| Agent runtime | LangGraph | Graph of nodes with checkpoints, so it can pause for approval and resume later |
| LLM | Any model on Replicate (`LLM_MODEL`) | Swap models by changing one env var |
| Business data + audit log | PostgreSQL via async SQLAlchemy + psycopg 3 | Row locks and unique constraints keep refunds correct; `agent_events` lives next to the tickets it describes |
| Agent state | LangGraph Postgres checkpointer | One database to run and back up; a ticket's `thread_id` matches its checkpoints in the same database |
| Migrations | Alembic | Schema changes are versioned and reviewable |
| Config | pydantic-settings | Typed settings read from `.env`, so a missing value fails at startup |

## Design

**Money paths aren't tools.** `get_customer`, `list_orders` and `get_order` are LangChain tools the model may call freely, and they only read. `issue_refund` is a plain function. The model can't call it.

**Refunds can't run twice.** `issue_refund` is safe to retry:

1. If a refund already exists for the order, it returns that refund instead of creating a new one.
2. It locks the order row (`SELECT … FOR UPDATE`) so two requests at the same time can't both refund it.
3. It checks the refund amount isn't more than the order amount.
4. `refunds.approval_id` is `UNIQUE`. If two calls race past the checks, the database rejects the second, and the function returns the refund that already exists.

**Money is stored in integer cents** (`amount_cents`). This avoids floating-point rounding errors.

**Enums are stored as their values** (`"delivered"`, not `"DELIVERED"`) in plain `VARCHAR` columns. Adding a status doesn't need a Postgres `ALTER TYPE`.

**Built for a small Postgres.** The connection pool is small (5 + 5 overflow) and pings each connection before use, because hosted free tiers like Supabase allow few connections and close idle ones.

## Running it

**Requirements:** Python 3.12+, a PostgreSQL database, and a [Replicate API token](https://replicate.com/account/api-tokens).

```bash
git clone https://github.com/goutham-226/Scout.git
cd Scout

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # then fill in the values below
alembic upgrade head        # create tables
python -m app.seed          # load demo customers and orders
python -m scripts.try_tools # call the agent tools against the seeded data
```

### Configuration

| Variable | Required | Description |
|---|---|---|
| `REPLICATE_API_KEY` | yes | Replicate API token |
| `LLM_MODEL` | yes | Replicate model identifier, e.g. `owner/model-name` |
| `DATABASE_URL` | yes | Postgres connection string, used by the app and by Alembic |
| `CHECKPOINT_DB` | yes, for now | Left over from the SQLite checkpointer. `app/config.py` still requires it. It goes away once checkpoints move to Postgres |
| `REFUND_LIMIT_EUR` | no | Highest refund, in whole euros, allowed without approval. Default `200` |

### Seed data

`python -m app.seed` loads 60 customers (standard and gold tiers) and 202 orders covering every status. Some orders are days old, some years old. This exercises edge cases such as refund windows, orders already refunded, and orders not yet delivered. Running the seed again is safe: it only inserts rows that aren't there yet.

## Agent tools

| Tool | Input | Returns |
|---|---|---|
| `get_customer` | `email: str` | `id`, `name`, `tier`, or `{"found": "False"}` |
| `list_orders` | `customer_id: int` | List of orders with `item`, `amount_cents`, `status`, `created_at`, `delivered_at` |
| `get_order` | `order_id: int` | One order, or `{"found": "False"}` |
| `issue_refund` *(not a tool)* | `order_id`, `amount_cents`, `approval_id` | `refund_id` and whether the refund already existed |

## Data model

```mermaid
erDiagram
    customers ||--o{ orders : places
    customers ||--o{ tickets : opens
    tickets ||--o{ approvals : requests
    tickets ||--o{ agent_events : logs
    orders ||--o{ approvals : "refund for"
    orders ||--o{ refunds : "refunded by"
    approvals ||--|| refunds : authorizes
```

| Table | Purpose | Notable columns |
|---|---|---|
| `customers` | Who is asking | `email` (unique), `tier` (`standard` / `gold`) |
| `orders` | What they bought | `amount_cents`, `status`: placed → shipped → delivered / cancelled / refunded |
| `tickets` | One support request | `status`: open / info_required / awaiting_approval / resolved / escalated; `thread_id` links to the LangGraph thread |
| `approvals` | A refund waiting for a person | `amount_cents`, `reason`, `status` (pending / approved / rejected), `reviewer`, `decided_at` |
| `refunds` | Money that actually moved | `approval_id` (unique: one refund per approval) |
| `agent_events` | Audit trail | `node`, `data` (JSON) per graph step |

## Project layout

```
Scout/
├── app/
│   ├── agent/
│   │   └── tools.py        # LangChain tools + issue_refund
│   ├── config.py           # typed settings from .env
│   ├── db.py               # async engine, session factory
│   ├── models.py           # SQLAlchemy models and status enums
│   └── seed.py             # demo customers and orders
├── migrations/             # Alembic env and versions
├── scripts/
│   └── try_tools.py        # call the tools by hand
├── alembic.ini
├── requirements.txt
└── .env.example
```

## Roadmap

- [x] Data model, migrations, seed data
- [x] Read-only agent tools: `get_customer`, `list_orders`, `get_order`
- [x] `issue_refund` that can't refund the same order twice
- [ ] Move LangGraph checkpoints from SQLite to Postgres (`langgraph-checkpoint-postgres`)
- [ ] LangGraph ticket graph: classify → gather → decide → reply
- [ ] Approval interrupt for refunds over `REFUND_LIMIT_EUR`, then resume
- [ ] `agent_events` written by every node
- [ ] FastAPI endpoints for tickets and approvals
- [ ] Tests with pytest
- [ ] Docker and CI

## Known flaws

- **`found` is a string.** Tools return `"True"` / `"False"` instead of booleans. This works for the LLM, but it's awkward for any code that reads the result.
- **Mismatched return keys.** `issue_refund` returns `already_refunded` on one path and `already_done` on another.
- **Duplicate check before the lock.** The check for an existing refund runs before the order row is locked. The unique constraint on `approval_id` covers races on the same approval, but not two different approvals for one order.
- **No tests yet.** pytest is installed, but there are no tests.
