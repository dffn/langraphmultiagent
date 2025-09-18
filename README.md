# LangGraph Multi-Agent App (Scaffold)

A scaffold for a multi-agent LangGraph application with these agents:

- Email Comprehension Agent (Bedrock LLM + Pydantic)
- Policy Validation Agent (uses Data Synapse persistence abstraction)
- Document Intelligence Agent (Textract + LLM)
- Servicing Agent (policy update)
- Data Synapse Agent (DynamoDB access via data access APIs)

## Structure

- `agents/` — all agents, each exposing `run(state: GraphState) -> GraphState`
- `graph_state/` — Pydantic `GraphState` models
- `data_access/` — repositories (DynamoDB wrapper)
- `config/` — `settings.py` with `pydantic.BaseSettings`
- `utils/` — helpers (logging, json)
- `workflow.py` — routing across agents using LangGraph when available
- `app.py` — entrypoint

## Run

Install deps (optional packages are included):

```powershell
# From the parent folder of this package
python -m venv .venv ; .venv\\Scripts\\Activate.ps1
pip install -r langraphmultiagent\\requirements.txt
```

Run the demo (run from the PARENT folder so the package can be imported):

```powershell
# From the parent folder
python -m langraphmultiagent.app
# or simply
python -m langraphmultiagent
```

Note: Running directly inside the `langraphmultiagent/` folder breaks absolute imports (ModuleNotFoundError). Always run from its parent or install the package.

Note: AWS integrations are stubbed. Configure credentials and services before enabling real calls.
