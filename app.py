"""Streamlit dashboard: wizard-driven creation of agents and tools."""
from __future__ import annotations

import json

import streamlit as st

import storage
from wizards import agent_wizard, tool_wizard

st.set_page_config(page_title="Agent & Tool Wizard", page_icon=":robot_face:", layout="wide")


def _sidebar() -> str:
    st.sidebar.title("Agent & Tool Wizard")
    st.sidebar.caption("Build agents and tools step-by-step.")
    page = st.sidebar.radio(
        "Navigate",
        ["Dashboard", "New Agent", "New Tool", "Agents", "Tools"],
        key="nav",
    )
    st.sidebar.divider()
    st.sidebar.metric("Agents", len(storage.list_agents()))
    st.sidebar.metric("Tools", len(storage.list_tools()))
    return page


def _dashboard() -> None:
    st.title("Dashboard")
    st.write("Welcome. Use the wizards to define new agents and tools.")
    cols = st.columns(2)
    with cols[0]:
        with st.container(border=True):
            st.subheader("Agents")
            agents = storage.list_agents()
            if not agents:
                st.caption("No agents yet.")
            else:
                for a in agents[-5:][::-1]:
                    st.markdown(f"- **{a['name']}** — {a.get('role', '')}")
            if st.button("Create agent", key="dash_new_agent"):
                st.session_state["nav"] = "New Agent"
                st.rerun()
    with cols[1]:
        with st.container(border=True):
            st.subheader("Tools")
            tools = storage.list_tools()
            if not tools:
                st.caption("No tools yet.")
            else:
                for t in tools[-5:][::-1]:
                    st.markdown(f"- **{t['name']}** _( {t['kind']} )_")
            if st.button("Create tool", key="dash_new_tool"):
                st.session_state["nav"] = "New Tool"
                st.rerun()


def _agents_list() -> None:
    st.title("Agents")
    agents = storage.list_agents()
    if not agents:
        st.info("No agents yet. Use **New Agent** to create one.")
        return
    for a in agents:
        with st.expander(f"{a['name']}  ·  {a.get('role', '')}", expanded=False):
            cols = st.columns([3, 1, 1])
            cols[0].markdown(f"**Model:** `{a.get('model', '?')}`  · id `{a['id']}`")
            if cols[1].button("Edit", key=f"edit_a_{a['id']}"):
                agent_wizard.load_for_edit(a["id"])
                st.session_state["nav"] = "New Agent"
                st.rerun()
            if cols[2].button("Delete", key=f"del_a_{a['id']}"):
                storage.delete_agent(a["id"])
                st.rerun()
            tool_names = [t["name"] for t in storage.list_tools() if t["id"] in a.get("tool_ids", [])]
            st.markdown(f"**Tools:** {', '.join(tool_names) if tool_names else '_none_'}")
            if a.get("guardrails"):
                st.markdown("**Guardrails:**")
                for g in a["guardrails"]:
                    st.markdown(f"- {g}")
            st.markdown("**System prompt:**")
            st.code(a.get("system_prompt", ""), language="markdown")
            st.download_button(
                "Download JSON",
                data=json.dumps(a, indent=2, default=str),
                file_name=f"agent-{a['name']}.json",
                mime="application/json",
                key=f"dl_a_{a['id']}",
            )


def _tools_list() -> None:
    st.title("Tools")
    tools = storage.list_tools()
    if not tools:
        st.info("No tools yet. Use **New Tool** to create one.")
        return
    for t in tools:
        with st.expander(f"{t['name']}  ·  {t['kind']}", expanded=False):
            cols = st.columns([3, 1, 1])
            cols[0].markdown(f"id `{t['id']}`")
            if cols[1].button("Edit", key=f"edit_t_{t['id']}"):
                tool_wizard.load_for_edit(t["id"])
                st.session_state["nav"] = "New Tool"
                st.rerun()
            if cols[2].button("Delete", key=f"del_t_{t['id']}"):
                storage.delete_tool(t["id"])
                st.rerun()
            st.markdown(f"**Description:** {t.get('description', '')}")
            if t.get("parameters"):
                st.markdown("**Parameters:**")
                st.dataframe(t["parameters"], use_container_width=True, hide_index=True)
            st.markdown("**Implementation:**")
            st.code(
                t.get("implementation", ""),
                language="python" if t["kind"] == "python" else "text",
            )
            st.download_button(
                "Download JSON",
                data=json.dumps(t, indent=2, default=str),
                file_name=f"tool-{t['name']}.json",
                mime="application/json",
                key=f"dl_t_{t['id']}",
            )


def main() -> None:
    page = _sidebar()
    if page == "Dashboard":
        _dashboard()
    elif page == "New Agent":
        agent_wizard.render()
    elif page == "New Tool":
        tool_wizard.render()
    elif page == "Agents":
        _agents_list()
    elif page == "Tools":
        _tools_list()


if __name__ == "__main__":
    main()
