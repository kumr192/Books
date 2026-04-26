"""JSON-backed storage for agents and tools."""
from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).parent / "data"
AGENTS_FILE = DATA_DIR / "agents.json"
TOOLS_FILE = DATA_DIR / "tools.json"


def _ensure_files() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for f in (AGENTS_FILE, TOOLS_FILE):
        if not f.exists():
            f.write_text("[]")


def _load(path: Path) -> list[dict[str, Any]]:
    _ensure_files()
    try:
        return json.loads(path.read_text() or "[]")
    except json.JSONDecodeError:
        return []


def _save(path: Path, items: list[dict[str, Any]]) -> None:
    _ensure_files()
    path.write_text(json.dumps(items, indent=2, default=str))


def list_tools() -> list[dict[str, Any]]:
    return _load(TOOLS_FILE)


def list_agents() -> list[dict[str, Any]]:
    return _load(AGENTS_FILE)


def get_tool(tool_id: str) -> dict[str, Any] | None:
    return next((t for t in list_tools() if t["id"] == tool_id), None)


def get_agent(agent_id: str) -> dict[str, Any] | None:
    return next((a for a in list_agents() if a["id"] == agent_id), None)


def save_tool(tool: dict[str, Any]) -> dict[str, Any]:
    tools = list_tools()
    if "id" not in tool or not tool["id"]:
        tool["id"] = uuid.uuid4().hex[:8]
        tool["created_at"] = datetime.utcnow().isoformat()
    tool["updated_at"] = datetime.utcnow().isoformat()
    tools = [t for t in tools if t["id"] != tool["id"]] + [tool]
    _save(TOOLS_FILE, tools)
    return tool


def save_agent(agent: dict[str, Any]) -> dict[str, Any]:
    agents = list_agents()
    if "id" not in agent or not agent["id"]:
        agent["id"] = uuid.uuid4().hex[:8]
        agent["created_at"] = datetime.utcnow().isoformat()
    agent["updated_at"] = datetime.utcnow().isoformat()
    agents = [a for a in agents if a["id"] != agent["id"]] + [agent]
    _save(AGENTS_FILE, agents)
    return agent


def delete_tool(tool_id: str) -> None:
    _save(TOOLS_FILE, [t for t in list_tools() if t["id"] != tool_id])


def delete_agent(agent_id: str) -> None:
    _save(AGENTS_FILE, [a for a in list_agents() if a["id"] != agent_id])
