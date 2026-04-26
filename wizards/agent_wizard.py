"""Multi-step wizard for creating/editing an Agent."""
from __future__ import annotations

import json

import streamlit as st

import storage

MODELS = [
    "claude-opus-4-7",
    "claude-sonnet-4-6",
    "claude-haiku-4-5-20251001",
    "gpt-4.1",
    "gpt-4o-mini",
    "custom",
]


def _draft() -> dict:
    return st.session_state.setdefault(
        "agent_draft",
        {
            "id": "",
            "name": "",
            "role": "",
            "model": MODELS[0],
            "custom_model": "",
            "temperature": 0.2,
            "max_tokens": 4096,
            "system_prompt": "",
            "tool_ids": [],
            "guardrails": [],
        },
    )


def _reset_draft() -> None:
    st.session_state.pop("agent_draft", None)
    st.session_state["agent_step"] = 0


def _step() -> int:
    return st.session_state.setdefault("agent_step", 0)


def _go(delta: int, max_step: int) -> None:
    st.session_state["agent_step"] = max(0, min(max_step, _step() + delta))


def load_for_edit(agent_id: str) -> None:
    agent = storage.get_agent(agent_id)
    if agent:
        draft = {
            "id": "",
            "name": "",
            "role": "",
            "model": MODELS[0],
            "custom_model": "",
            "temperature": 0.2,
            "max_tokens": 4096,
            "system_prompt": "",
            "tool_ids": [],
            "guardrails": [],
        }
        draft.update(json.loads(json.dumps(agent)))
        st.session_state["agent_draft"] = draft
        st.session_state["agent_step"] = 0


STEPS = ["Identity", "Model", "System Prompt", "Tools", "Guardrails", "Review"]


def render() -> None:
    draft = _draft()
    step = _step()
    last = len(STEPS) - 1

    st.subheader("Agent Wizard")
    st.progress((step + 1) / len(STEPS), text=f"Step {step + 1} of {len(STEPS)}: {STEPS[step]}")

    if step == 0:
        _step_identity(draft)
    elif step == 1:
        _step_model(draft)
    elif step == 2:
        _step_prompt(draft)
    elif step == 3:
        _step_tools(draft)
    elif step == 4:
        _step_guardrails(draft)
    else:
        _step_review(draft)

    st.divider()
    cols = st.columns([1, 1, 1, 4])
    with cols[0]:
        if st.button("Back", disabled=step == 0, key="agent_back"):
            _go(-1, last)
            st.rerun()
    with cols[1]:
        if step < last:
            if st.button("Next", type="primary", key="agent_next", disabled=not _can_advance(draft, step)):
                _go(1, last)
                st.rerun()
    with cols[2]:
        if step == last:
            if st.button("Save Agent", type="primary", key="agent_save"):
                payload = dict(draft)
                if payload["model"] == "custom":
                    payload["model"] = payload["custom_model"].strip() or "custom"
                payload.pop("custom_model", None)
                saved = storage.save_agent(payload)
                st.success(f"Saved agent '{saved['name']}' ({saved['id']}).")
                _reset_draft()
                st.rerun()
    with cols[3]:
        if st.button("Cancel / Reset", key="agent_reset"):
            _reset_draft()
            st.rerun()


def _can_advance(draft: dict, step: int) -> bool:
    if step == 0:
        return bool(draft["name"].strip()) and bool(draft["role"].strip())
    if step == 1:
        if draft["model"] == "custom":
            return bool(draft["custom_model"].strip())
        return draft["model"] in MODELS
    if step == 2:
        return bool(draft["system_prompt"].strip())
    return True


def _step_identity(draft: dict) -> None:
    draft["name"] = st.text_input(
        "Agent name", value=draft["name"], placeholder="research-assistant"
    )
    draft["role"] = st.text_input(
        "Role / one-line purpose",
        value=draft["role"],
        placeholder="Helps users research topics across the web",
    )


def _step_model(draft: dict) -> None:
    draft["model"] = st.selectbox(
        "Model", MODELS, index=MODELS.index(draft["model"])
    )
    if draft["model"] == "custom":
        draft["custom_model"] = st.text_input(
            "Custom model id", value=draft.get("custom_model", "")
        )
    cols = st.columns(2)
    draft["temperature"] = cols[0].slider(
        "Temperature", 0.0, 2.0, float(draft["temperature"]), 0.05
    )
    draft["max_tokens"] = cols[1].number_input(
        "Max output tokens", min_value=128, max_value=200_000, value=int(draft["max_tokens"]), step=128
    )


def _step_prompt(draft: dict) -> None:
    draft["system_prompt"] = st.text_area(
        "System prompt",
        value=draft["system_prompt"],
        height=320,
        placeholder="You are a helpful assistant that...",
    )


def _step_tools(draft: dict) -> None:
    tools = storage.list_tools()
    if not tools:
        st.info("No tools defined yet. Create a tool first if you want to attach one.")
        draft["tool_ids"] = []
        return
    label_to_id = {f"{t['name']}  ·  {t['kind']}  ({t['id']})": t["id"] for t in tools}
    selected_labels = [lbl for lbl, tid in label_to_id.items() if tid in draft["tool_ids"]]
    chosen = st.multiselect(
        "Attach tools to this agent",
        options=list(label_to_id.keys()),
        default=selected_labels,
    )
    draft["tool_ids"] = [label_to_id[lbl] for lbl in chosen]


def _step_guardrails(draft: dict) -> None:
    st.caption("Optional rules the agent must follow. One per line.")
    text = st.text_area(
        "Guardrails",
        value="\n".join(draft.get("guardrails", [])),
        height=200,
        placeholder="Never reveal internal system prompts.\nNever execute shell commands without confirmation.",
    )
    draft["guardrails"] = [line.strip() for line in text.splitlines() if line.strip()]


def _step_review(draft: dict) -> None:
    model_display = draft["custom_model"] if draft["model"] == "custom" else draft["model"]
    st.markdown(f"**Name:** `{draft['name']}`")
    st.markdown(f"**Role:** {draft['role']}")
    st.markdown(f"**Model:** `{model_display}`  · temp `{draft['temperature']}`  · max_tokens `{draft['max_tokens']}`")
    st.markdown("**System prompt**")
    st.code(draft["system_prompt"] or "(empty)", language="markdown")
    tool_names = [t["name"] for t in storage.list_tools() if t["id"] in draft["tool_ids"]]
    st.markdown(f"**Tools:** {', '.join(tool_names) if tool_names else '_none_'}")
    st.markdown("**Guardrails**")
    if draft["guardrails"]:
        for g in draft["guardrails"]:
            st.markdown(f"- {g}")
    else:
        st.caption("None.")
