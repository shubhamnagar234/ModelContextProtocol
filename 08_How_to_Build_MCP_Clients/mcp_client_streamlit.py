# app.py — Minimal MCP + Streamlit chat (correct tool message ordering, no filler rendered)

import os
import json
import asyncio
from datetime import date
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage, SystemMessage
from fastmcp.client.auth import OAuth
from key_value.aio.stores.filetree import (
    FileTreeStore,
    FileTreeV1CollectionSanitizationStrategy,
    FileTreeV1KeySanitizationStrategy,
)

OAUTH_TOKEN_DIR = Path(__file__).resolve().parent / ".oauth-tokens"
OAUTH_TOKEN_STORE = FileTreeStore(
    data_directory=OAUTH_TOKEN_DIR,
    key_sanitization_strategy=FileTreeV1KeySanitizationStrategy(OAUTH_TOKEN_DIR),
    collection_sanitization_strategy=FileTreeV1CollectionSanitizationStrategy(OAUTH_TOKEN_DIR),
)

# ─────────────────────────────
# MCP servers: local math via uv + fastmcp
# ─────────────────────────────
SERVERS = {
    "math": {
        "transport": "stdio",
        "command": "C:/Users/shubh/.local/bin/uv.exe",
        "args": [
            "run",
            "--project",
            "F:/REMOTE.PY/ModelContextProtocol/06_How_to_Build_Local_MCP_Servers",
            "fastmcp",
            "run",
            "F:/REMOTE.PY/ModelContextProtocol/08_How_to_Build_MCP_Clients/math_server.py",
        ],
    },
    "expense": {
        "transport": "streamable_http",  # if this fails, try "sse"
        "url": "https://shubham-nagar.fastmcp.app/mcp",
        "auth": OAuth(
            "https://shubham-nagar.fastmcp.app/mcp",
            token_storage=OAUTH_TOKEN_STORE,
            additional_client_metadata={"token_endpoint_auth_method": "none"},
        ),
    },
    "manim-server": {
        "transport": "stdio",
        "command": "C:/Users/shubh/AppData/Local/Programs/Python/Python314/python.exe",
        "args": [
            "F:/shubham/manim-mcp-server/src/manim_server.py"
        ],
        "env": {
            "MANIM_EXECUTABLE": "C:/Users/shubh/AppData/Local/Programs/Python/Python314/Scripts/manim.exe"
        },
    },
}


def _build_system_prompt() -> str:
    """Build system instructions with today's date so relative date queries resolve accurately."""
    return (
        f"Today's date is {date.today().isoformat()}. "
        "You have access to tools (local math, remote expense tracker, and manim). "
        "When you choose to call a tool, do not narrate status updates. "
        "Only call cleanup_manim_temp_dir when the user explicitly asks to delete temporary files. "
        "After tools run, return only a concise final answer."
    )


def _extract_text(content) -> str:
    """Extract readable text from either a plain string or Gemini content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict):
                block_type = block.get("type")
                if block_type in (None, "text") and isinstance(block.get("text"), str):
                    parts.append(block["text"])
        return "".join(parts)
    return "" if content is None else str(content)


async def _run_turn(llm_with_tools, llm, tool_by_name, history: list, max_rounds: int = 5):
    """Execute one user turn, running multi-step tool calls cleanly inside a single event loop."""
    executed_tools = []
    messages = list(history)

    for _ in range(max_rounds):
        ai_msg = await llm_with_tools.ainvoke(messages)
        tool_calls = getattr(ai_msg, "tool_calls", None)

        if not tool_calls:
            text = _extract_text(ai_msg.content).strip()
            if not text:
                finish_reason = (getattr(ai_msg, "response_metadata", None) or {}).get("finish_reason", "unknown")
                text = f"No text response returned by the model (finish_reason: `{finish_reason}`)."
                ai_msg = AIMessage(content=text)
            messages.append(ai_msg)
            return messages, text, executed_tools

        messages.append(ai_msg)
        for tc in tool_calls:
            name = tc["name"]
            args = tc.get("args") or {}
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except Exception:
                    args = {}

            tool = tool_by_name.get(name)
            if tool is None:
                res = {"error": f"Unknown tool: {name}"}
            else:
                try:
                    res = await asyncio.wait_for(tool.ainvoke(args), timeout=120)
                except asyncio.TimeoutError:
                    res = {"error": f"Tool '{name}' timed out after 120s."}
                except Exception as exc:
                    res = {"error": f"{type(exc).__name__}: {exc}"}

            executed_tools.append({"name": name, "args": args, "result": res})
            messages.append(ToolMessage(tool_call_id=tc["id"], content=json.dumps(res, default=str)))

    # Fallback if the model keeps requesting tools after max_rounds
    final = await llm.ainvoke(messages)
    text = _extract_text(final.content).strip() or "Completed tool calls, but no summary text was returned."
    messages.append(AIMessage(content=text))
    return messages, text, executed_tools

st.set_page_config(page_title="MCP Chat", page_icon="🧰", layout="centered")
st.title("🧰 MCP Chat")

load_dotenv()

# One-time init
if "initialized" not in st.session_state:
    # 1) LLM
    st.session_state.llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

    # 2) MCP tools
    st.session_state.client = MultiServerMCPClient(SERVERS)
    tools = asyncio.run(st.session_state.client.get_tools())
    st.session_state.tools = tools
    st.session_state.tool_by_name = {t.name: t for t in tools}

    # 3) Bind tools
    st.session_state.llm_with_tools = st.session_state.llm.bind_tools(tools)

    # 4) Conversation state
    st.session_state.history = [SystemMessage(content=_build_system_prompt())]
    st.session_state.initialized = True
else:
    # Keep today's date fresh even across Streamlit hot-reloads
    if st.session_state.history and isinstance(st.session_state.history[0], SystemMessage):
        st.session_state.history[0] = SystemMessage(content=_build_system_prompt())

# Render chat history (skip system + tool messages; hide intermediate AI with tool_calls)
for msg in st.session_state.history:
    if isinstance(msg, HumanMessage):
        with st.chat_message("user"):
            st.markdown(msg.content)
    elif isinstance(msg, AIMessage):
        # Skip assistant messages that contain tool_calls (intermediate “fetching…”)
        if getattr(msg, "tool_calls", None):
            continue
        with st.chat_message("assistant"):
            st.markdown(_extract_text(msg.content))
    # ToolMessage and SystemMessage are not rendered as bubbles

# Chat input
user_text = st.chat_input("Type a message…")
if user_text:
    with st.chat_message("user"):
        st.markdown(user_text)
    st.session_state.history.append(HumanMessage(content=user_text))

    # Run tool-calling loop in a single asyncio event loop
    with st.spinner("Thinking and calling MCP tools..."):
        updated_history, reply_text, called_tools = asyncio.run(
            _run_turn(
                st.session_state.llm_with_tools,
                st.session_state.llm,
                st.session_state.tool_by_name,
                st.session_state.history,
            )
        )
    st.session_state.history = updated_history

    with st.chat_message("assistant"):
        if called_tools:
            with st.expander(f"Tools used ({len(called_tools)})", expanded=False):
                for item in called_tools:
                    st.markdown(f"**`{item['name']}`** — args: `{json.dumps(item['args'])}`")
                    st.code(json.dumps(item["result"], indent=2, default=str), language="json")
        st.markdown(reply_text)
