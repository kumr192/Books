"""Multi-step wizard for creating/editing a Tool."""
from __future__ import annotations

import json

import streamlit as st

import storage

PARAM_TYPES = ["string", "number", "integer", "boolean", "array", "object"]
TOOL_KINDS = ["python", "http", "shell", "mcp"]


def _draft() -> dict:
    return st.session_state.setdefault(
        "tool_draft",
        {
            "id": "",
            "name": "",
            "description": "",
            "kind": "python",
            "parameters": [],
            "implementation": "",
        },
    )


def _reset_draft() -> None:
    st.session_state.pop("tool_draft", None)
    st.session_state["tool_step"] = 0


def _step() -> int:
    return st.session_state.setdefault("tool_step", 0)


def _go(delta: int, max_step: int) -> None:
    st.session_state["tool_step"] = max(0, min(max_step, _step() + delta))


def load_for_edit(tool_id: str) -> None:
    tool = storage.get_tool(tool_id)
    if tool:
        st.session_state["tool_draft"] = json.loads(json.dumps(tool))
        st.session_state["tool_step"] = 0


STEPS = ["Basics", "Type", "Parameters", "Implementation", "Review"]


def render() -> None:
    draft = _draft()
    step = _step()
    last = len(STEPS) - 1

    st.subheader("Tool Wizard")
    st.progress((step + 1) / len(STEPS), text=f"Step {step + 1} of {len(STEPS)}: {STEPS[step]}")

    if step == 0:
        _step_basics(draft)
    elif step == 1:
        _step_kind(draft)
    elif step == 2:
        _step_parameters(draft)
    elif step == 3:
        _step_implementation(draft)
    else:
        _step_review(draft)

    st.divider()
    cols = st.columns([1, 1, 1, 4])
    with cols[0]:
        if st.button("Back", disabled=step == 0, key="tool_back"):
            _go(-1, last)
            st.rerun()
    with cols[1]:
        if step < last:
            if st.button("Next", type="primary", key="tool_next", disabled=not _can_advance(draft, step)):
                _go(1, last)
                st.rerun()
    with cols[2]:
        if step == last:
            if st.button("Save Tool", type="primary", key="tool_save"):
                saved = storage.save_tool(draft)
                st.success(f"Saved tool '{saved['name']}' ({saved['id']}).")
                _reset_draft()
                st.rerun()
    with cols[3]:
        if st.button("Cancel / Reset", key="tool_reset"):
            _reset_draft()
            st.rerun()


def _can_advance(draft: dict, step: int) -> bool:
    if step == 0:
        return bool(draft["name"].strip()) and bool(draft["description"].strip())
    if step == 1:
        return draft["kind"] in TOOL_KINDS
    if step == 2:
        names = [p["name"].strip() for p in draft["parameters"]]
        return all(names) and len(names) == len(set(names))
    if step == 3:
        return bool(draft["implementation"].strip())
    return True


def _step_basics(draft: dict) -> None:
    draft["name"] = st.text_input(
        "Tool name", value=draft["name"], placeholder="search_web", help="A unique identifier."
    )
    draft["description"] = st.text_area(
        "Description",
        value=draft["description"],
        placeholder="What does this tool do? When should an agent call it?",
        height=120,
    )


def _step_kind(draft: dict) -> None:
    draft["kind"] = st.radio(
        "Tool type",
        TOOL_KINDS,
        index=TOOL_KINDS.index(draft["kind"]),
        horizontal=True,
        captions=[
            "Inline Python function",
            "HTTP endpoint",
            "Shell command",
            "MCP server tool",
        ],
    )


def _step_parameters(draft: dict) -> None:
    st.caption("Define the inputs the agent must provide when calling this tool.")

    for i, param in enumerate(list(draft["parameters"])):
        with st.container(border=True):
            cols = st.columns([3, 2, 1, 1])
            param["name"] = cols[0].text_input("Name", value=param.get("name", ""), key=f"pname_{i}")
            param["type"] = cols[1].selectbox(
                "Type",
                PARAM_TYPES,
                index=PARAM_TYPES.index(param.get("type", "string")),
                key=f"ptype_{i}",
            )
            param["required"] = cols[2].checkbox(
                "Required", value=param.get("required", True), key=f"preq_{i}"
            )
            if cols[3].button("Remove", key=f"prm_{i}"):
                draft["parameters"].pop(i)
                st.rerun()
            param["description"] = st.text_input(
                "Description",
                value=param.get("description", ""),
                key=f"pdesc_{i}",
                placeholder="What this parameter represents",
            )

    if st.button("Add parameter", key="pad_add"):
        draft["parameters"].append(
            {"name": "", "type": "string", "required": True, "description": ""}
        )
        st.rerun()


def _step_implementation(draft: dict) -> None:
    kind = draft["kind"]
    placeholders = {
        "python": "def run(**kwargs):\n    # your code here\n    return {\"ok\": True}",
        "http": "POST https://api.example.com/v1/search\nHeaders:\n  Authorization: Bearer ${API_KEY}",
        "shell": "rg --json {{query}} {{path}}",
        "mcp": "server: my-mcp\ntool: search\n",
    }
    label = {
        "python": "Python implementation",
        "http": "HTTP request spec",
        "shell": "Shell command template",
        "mcp": "MCP tool reference",
    }[kind]
    draft["implementation"] = st.text_area(
        label,
        value=draft["implementation"],
        height=260,
        placeholder=placeholders[kind],
    )


def _step_review(draft: dict) -> None:
    st.markdown(f"**Name:** `{draft['name']}`")
    st.markdown(f"**Type:** `{draft['kind']}`")
    st.markdown(f"**Description:** {draft['description']}")
    st.markdown("**Parameters**")
    if draft["parameters"]:
        st.dataframe(draft["parameters"], use_container_width=True, hide_index=True)
    else:
        st.caption("No parameters.")
    st.markdown("**Implementation**")
    st.code(draft["implementation"] or "(empty)", language="python" if draft["kind"] == "python" else "text")
