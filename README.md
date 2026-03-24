# Multi-Agent Financial Risk Orchestration Demo

This repository is a small Python demo for LLM-driven orchestration across three specialist agents:

- `PortfolioAgent`: fetches holdings from Postgres and computes exposure
- `MarketAgent`: fetches market context for the exposed sectors
- `RiskAgent`: computes risk, then asks the LLM to explain the result and recommend actions

The orchestrator supports two execution styles:

- `deterministic`: fixed pipeline, always `portfolio -> market -> risk`
- `agentic`: the LLM decides which agents to call and in what order

`app/main.py` currently boots the system in `agentic` mode.

## What The Demo Shows

The codebase is useful for demonstrating three orchestration patterns:

1. Request rejected before any specialist agent or tool runs
2. Limited execution with only one tool call
3. Full multi-agent orchestration across portfolio, market, and risk

This makes it a good teaching repo for the difference between:

- LLM classification
- tool selection
- agent sequencing
- full orchestration

## Architecture

### Architectural Diagram

```mermaid
flowchart TD
    U[User]
    CLI[CLI Loop<br/>app/main.py]
    O[OrchestratorAgent]
    LLM[LLMClient<br/>OpenAI chat.completions]
    PA[PortfolioAgent]
    MA[MarketAgent]
    RA[RiskAgent]
    PT[GetPortfolioTool]
    MT[MarketDataTool]
    RT[RiskModelTool]
    DB[(Postgres<br/>seeded portfolio)]

    U --> CLI
    CLI --> O
    O --> LLM
    O --> PA
    O --> MA
    O --> RA

    PA --> LLM
    PA --> PT
    PT --> DB

    MA --> LLM
    MA --> MT

    RA --> LLM
    RA --> RT

    PA -. exposure .-> MA
    PA -. exposure .-> RA
    MA -. market context .-> RA
    RA --> CLI
    CLI --> U
```

What this diagram shows:

- The orchestrator is the top-level decision point
- Every agent uses the LLM for local decision-making
- Tools do the concrete work
- Agent-to-agent dependencies are passed as structured context, not direct calls

### Flow Diagram

```mermaid
flowchart TD
    A[User prompt] --> B[Orchestrator relevance check]
    B -->|NO| C[Return domain guardrail message]
    B -->|YES| D{Mode}
    D -->|deterministic| E[Run portfolio]
    D -->|agentic| F[Ask LLM for execution plan]
    F --> G[Execute planned steps]

    E --> H[PortfolioAgent decides whether to fetch holdings]
    G --> H

    H -->|fetch_portfolio=true| I[get_portfolio tool]
    H -->|fetch_portfolio=false| J[Skip tool]
    I --> K[Compute exposure locally]
    J --> K

    K --> L[MarketAgent decides whether to fetch market data]
    L -->|fetch_market=true| M[get_market_data tool]
    L -->|fetch_market=false| N[Skip tool]

    M --> O[RiskAgent decides whether to compute risk]
    N --> O
    O -->|compute_risk=true| P[compute_risk tool]
    O -->|compute_risk=false| Q[Skip tool]

    P --> R[LLM explanation]
    R --> S[LLM recommendations]
    Q --> T[Return partial context]
    S --> U[Return full orchestration result]
```

What this diagram shows:

- The first gate is relevance classification
- Agentic mode adds an LLM planning step before execution
- Each agent can choose to call a tool or skip it
- Risk explanation and recommendations are separate LLM steps after tool execution

### Runtime Flow

1. `app/main.py` starts a CLI chat loop and stores conversation history.
2. `OrchestratorAgent.run()` checks whether the request is relevant to portfolio or risk analysis.
3. If relevant:
   - `deterministic` mode runs all three agents in order
   - `agentic` mode asks the LLM to produce a plan, then executes that plan
4. Each specialist agent asks the LLM what to do before deciding whether to call its tool(s).
5. Results are printed to the terminal as nested Python dictionaries.

### Components

- `app/agents/orchestrator.py`: top-level planner and router
- `app/agents/portfolio_agent.py`: portfolio fetch + exposure analysis
- `app/agents/market_agent.py`: market context and scenario selection
- `app/agents/risk_agent.py`: risk scoring + LLM explanation/recommendations
- `app/tools/postgres_tool.py`: reads seeded holdings from Postgres
- `app/tools/market_tool.py`: simulates market data, with optional scenarios
- `app/tools/risk_model_tool.py`: computes aggregate and per-sector risk

### Seeded Demo Data

The Postgres seed creates one sample portfolio for `user_1`:

- `AAPL` / `tech` / `50000`
- `MSFT` / `tech` / `30000`
- `XOM` / `energy` / `20000`

That means the baseline exposure for `user_1` is:

- `tech`: `0.8`
- `energy`: `0.2`

## Setup

### 1. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2. Start Postgres with seeded data

```bash
docker-compose up -d
```

This starts a local database on `localhost:5432` and loads `app/db/seed.sql`.

### 3. Configure environment variables

Create or update `.env`:

```env
OPENAI_API_KEY=your_key_here
DB_URL=postgresql://postgres:postgres@localhost:5432/riskdb
```

`DB_URL` already defaults to the local Docker database if omitted.

### 4. Run the demo

```bash
python -m app.main
```

Type `exit` or `quit` to stop.

## How To Read The Console Output

The CLI prints internal tracing that makes the orchestration visible:

- `[Orchestrator] Mode: agentic`
- `[Orchestrator Relevance]: YES|NO`
- `[Orchestrator Plan RAW]: ...`
- `[Orchestrator] Executing: portfolio|market|risk`
- `[TOOL CALL] get_portfolio ...`
- `[TOOL CALL] get_market_data ...`
- `[TOOL CALL] compute_risk ...`

These log lines are the easiest way to verify how much orchestration happened for a prompt.

## Demo Prompt Matrix

The examples below are designed to show the three behaviors you asked for. Because several decisions are LLM-driven, treat the outcomes as expected demo behavior rather than strict guarantees.

### 1. No Tool Or Agent Call

Use a clearly irrelevant prompt:

```text
Tell me a joke about coffee.
```

Expected behavior:

- Orchestrator relevance check returns `NO`
- No `PortfolioAgent`, `MarketAgent`, or `RiskAgent` run after the orchestrator gate
- No `[TOOL CALL]` lines appear
- The system replies that it only handles portfolio and financial risk analysis

Why this works:

- `OrchestratorAgent._is_relevant()` short-circuits before any specialist agent is invoked
- There is still an LLM relevance check, but no downstream specialist-agent or tool execution

### 2. Few Tools Used

Use a prompt that only needs portfolio exposure:

```text
What sectors is my portfolio exposed to?
```

Expected behavior:

- Relevance check returns `YES`
- The agentic planner is likely to include only the `portfolio` agent
- `PortfolioAgent` is likely to call `get_portfolio`
- Exposure is computed locally inside the agent
- No market tool or risk tool is needed

What to look for in logs:

- One `[Orchestrator] Executing: portfolio`
- One `[TOOL CALL] get_portfolio ...`
- No `get_market_data`
- No `compute_risk`

Why this works:

- Exposure can be answered from holdings alone
- `compute_exposure()` is internal logic, not a tool

### 3. Orchestration In Action

Use a prompt that requires holdings, market context, stress behavior, and recommendations:

```text
Analyze my portfolio risk, simulate a tech crash, explain the result, and recommend what I should do.
```

Expected behavior:

- Relevance check returns `YES`
- Planner includes `portfolio`, `market`, and `risk`
- `PortfolioAgent` fetches holdings and computes exposure
- `MarketAgent` calls `get_market_data` and should prefer the `tech_crash` scenario
- `RiskAgent` calls `compute_risk`
- The LLM then generates a plain-English explanation and recommendations

What to look for in logs:

- `[Orchestrator] Executing: portfolio`
- `[TOOL CALL] get_portfolio ...`
- `[Orchestrator] Executing: market`
- `[TOOL CALL] get_market_data ... 'scenario': 'tech_crash'`
- `[Orchestrator] Executing: risk`
- `[TOOL CALL] compute_risk ...`

Why this works:

- This prompt requires multiple dependencies:
  - market analysis depends on exposure
  - risk analysis depends on both exposure and market context

## Suggested Live Demo Sequence

If you are presenting this project, use this order:

1. `Tell me a joke about coffee.`
2. `What sectors is my portfolio exposed to?`
3. `Analyze my portfolio risk, simulate a tech crash, explain the result, and recommend what I should do.`

That progression cleanly shows:

- zero specialist-agent execution
- single-tool execution
- full orchestration

## Smoke Checks

The repository currently includes two direct smoke scripts:

```bash
python test_get_portfolio_tool.py
python test_market_data_tool.py
```

Notes:

- These are simple scripts, not formal `pytest` tests
- `test_get_portfolio_tool.py` requires the local Postgres container to be running
- `test_market_data_tool.py` does not require the database

## Current Limitations

This README reflects the code as it exists today. The main limitations are:

- The CLI always starts in `agentic` mode, even though deterministic mode exists
- Several LLM decisions are parsed with `eval()`, which is acceptable for a demo but not production-safe
- Market data is random unless a scenario override such as `tech_crash` or `energy_boom` is selected
- The current tests are smoke scripts rather than an automated test suite
- The schema files under `app/schemas/` are currently unused

## File Map

- `app/main.py`: CLI entrypoint
- `app/config.py`: environment loading
- `app/db/connection.py`: Postgres connection helper
- `app/db/seed.sql`: demo dataset
- `app/agents/`: orchestrator and specialist agents
- `app/tools/`: tool implementations

## Example Output Shape

For a full orchestration run, the final Python dictionary generally looks like:

```python
{
    "portfolio": {
        "portfolio": [...],
        "exposure": {...},
        "breakdown": {...} | None
    },
    "market": {
        "tech": {"volatility": ..., "trend": ..., "shock": ...},
        "energy": {"volatility": ..., "trend": ..., "shock": ...}
    },
    "risk": {
        "risk": {
            "risk_score": ...,
            "risk_level": "LOW" | "MEDIUM" | "HIGH",
            "breakdown": {...}
        },
        "explanation": "...",
        "recommendations": "..."
    }
}
```
