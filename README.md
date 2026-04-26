# Agent & Tool Wizard

A Streamlit dashboard that walks you through creating **Agents** and **Tools** step by step.

## Features

- **Tool wizard** — basics → type (`python`, `http`, `shell`, `mcp`) → parameters → implementation → review
- **Agent wizard** — identity → model → system prompt → attached tools → guardrails → review
- **Manage** — list, edit, delete, and download saved agents and tools as JSON
- **Persistence** — definitions stored as JSON in `data/agents.json` and `data/tools.json`

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL Streamlit prints (default: <http://localhost:8501>).

## Layout

```
app.py              # Streamlit entry point + navigation + list views
storage.py          # JSON-backed persistence
wizards/
  agent_wizard.py   # Multi-step agent builder
  tool_wizard.py    # Multi-step tool builder
data/               # Created on first save
```
