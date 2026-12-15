# How to Build MCP Clients

## Overview

In this tutorial, we learn how to build our own **MCP Client** and connect it to multiple MCP servers simultaneously — including a local **Math** server (`stdio`), a protected remote **Expense Tracker** server (`streamable_http` with OAuth), and a local **Manim** animation server (`stdio`). We walk through the local math server setup, CLI client orchestration, OAuth authentication, Gemini tool-calling integration, and finally a clean **Streamlit** chatbot UI (`MCP Chat`) that interacts with all three servers in one unified interface.

## Series Recap & Structure (Why / What / How)

So far, this MCP (Model Context Protocol) series has covered seven tutorials organized into three conceptual parts to help you progress from theory to practice:

- **WHY**: Explores the fundamental need for MCP and why it is a valuable protocol to learn.
- **WHAT**: A detailed deep dive into the core architecture of MCP and its lifecycle, explaining how it functions from start to finish.
- **HOW**: The practical implementation phase, covering how to build, configure, and connect both local and remote MCP servers.

This final tutorial completes the **HOW** phase — and the series — by showing how to build custom **MCP Clients** (CLI and Streamlit GUI).

## Goal & Server Overview

The primary goal of this tutorial is to build a custom MCP client that handles normal conversation alongside automated tool calls across **three MCP servers simultaneously**:

- **Local Math MCP Server ([math_server.py](math_server.py))**: Runs locally over `stdio` and provides arithmetic tools (`add`, `subtract`, `multiply`, `divide`, `modulo`, `power`).
- **Remote Expense Tracker MCP Server (`https://shubham-nagar.fastmcp.app/mcp`)**: Runs on FastMCP Cloud over `streamable_http` with OAuth authentication and provides `add_expense`, `list_expenses`, and `summarize`.
- **Manim Animation MCP Server (`manim_server.py`)**: Runs locally over `stdio` to render Manim Python scenes into animated `.mp4` videos (`execute_manim_code`, `cleanup_manim_temp_dir`).

**Multi-Server MCP Client Architecture (`Goal & Server Overview`):**

![Goal and Server Overview](images/goal_and_server_overview.png)

## Project Structure & Files Overview

| File / Folder                                      | Purpose                                                                                                                                                       |
| :------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [math_server.py](math_server.py)                   | Local FastMCP arithmetic server exposing 6 math tools over `stdio`.                                                                                           |
| [mcp_client.py](mcp_client.py)                     | Asynchronous CLI MCP client connecting all 3 servers, handling OAuth, binding tools to Gemini, and running a single-prompt tool call flow.                    |
| [mcp_client_streamlit.py](mcp_client_streamlit.py) | Interactive Streamlit web chat app (`MCP Chat`) with multi-round tool execution, date-aware system instructions, and collapsible tool inspection.             |
| [pyproject.toml](pyproject.toml)                   | Project metadata and `uv`-managed dependencies (`fastmcp`, `langchain`, `langchain-google-genai`, `langchain-mcp-adapters`, `langchain-openai`, `streamlit`). |
| [.gitignore](.gitignore)                           | Keeps `.venv/`, `.env`, `.oauth-tokens/`, local SQLite files, and Python cache artifacts out of Git.                                                          |
| `.env`                                             | Stores your `GOOGLE_API_KEY` environment variable loaded by `python-dotenv` (git-ignored).                                                                    |
| `.oauth-tokens/`                                   | Persistent local token store created automatically by `FileTreeStore` after completing FastMCP Cloud OAuth sign-in (git-ignored).                             |
| `images/`                                          | Screenshots of the OAuth flow, CLI tool discovery, Streamlit chat demos, and the rendered `CircleScene.mp4` animation.                                        |

## Project Setup & Dependencies

1. **Install `uv`**:

   ```bash
   pip install uv
   ```

2. **Initialize the Project**:

   ```bash
   uv init .
   ```

3. **Install Dependencies**:

   ```bash
   uv add fastmcp langchain langchain-google-genai langchain-mcp-adapters langchain-openai streamlit
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in `08_How_to_Build_MCP_Clients/` with your Gemini API key:

   ```env
   GOOGLE_API_KEY=your_google_api_key_here
   ```

## Local Math MCP Server ([math_server.py](math_server.py))

Before connecting everything in the client, [math_server.py](math_server.py) defines a clean local FastMCP server named `"arith"` with six async arithmetic tools (`add`, `subtract`, `multiply`, `divide`, `modulo`, `power`), an input helper (`_as_number`) that accepts numbers or numeric strings, and zero-division guards.

### Code Walkthrough ([math_server.py](math_server.py))

```python
# arith_server.py
from __future__ import annotations
from fastmcp import FastMCP

mcp = FastMCP("arith")


def _as_number(x):
    # Accept ints/floats or numeric strings; raise clean errors otherwise
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, str):
        return float(x.strip())
    raise TypeError("Expected a number (int/float or numeric string)")


@mcp.tool()
async def add(a: float, b: float) -> float:
    """Return a + b."""
    return _as_number(a) + _as_number(b)


@mcp.tool()
async def subtract(a: float, b: float) -> float:
    """Return a - b."""
    return _as_number(a) - _as_number(b)


@mcp.tool()
async def multiply(a: float, b: float) -> float:
    """Return a * b."""
    return _as_number(a) * _as_number(b)


@mcp.tool()
async def divide(a: float, b: float) -> float:
    """Return a / b."""
    divisor = _as_number(b)
    if divisor == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return _as_number(a) / divisor


@mcp.tool()
async def modulo(a: float, b: float) -> float:
    """Return a % b."""
    divisor = _as_number(b)
    if divisor == 0:
        raise ZeroDivisionError("Cannot take modulo by zero")
    return _as_number(a) % divisor


@mcp.tool()
async def power(a: float, b: float) -> float:
    """Return a ** b."""
    return _as_number(a) ** _as_number(b)


if __name__ == "__main__":
    mcp.run()
```

### Commands to Run & Inspect the Math Server

- **Inspect with MCP Inspector**:

  ```bash
  uv run fastmcp dev inspector math_server.py
  ```

- **Run directly over `stdio`**:

  ```bash
  uv run fastmcp run math_server.py
  ```

## Connecting Multiple MCP Servers & Authentication (OAuth)

Both [mcp_client.py](mcp_client.py) and [mcp_client_streamlit.py](mcp_client_streamlit.py) define a shared `SERVERS` dictionary for `MultiServerMCPClient`:

1. **`"math"` (Local `stdio`)**: Launches [math_server.py](math_server.py) via `uv run --project ... fastmcp run math_server.py`.
2. **`"expense"` (Remote `streamable_http` + OAuth)**: Connects to `https://shubham-nagar.fastmcp.app/mcp` using FastMCP's `OAuth` helper.
3. **`"manim-server"` (Local `stdio`)**: Launches `manim_server.py` with `MANIM_EXECUTABLE` configured in `env`.

### How OAuth Works for the Protected Remote Server

Because the remote Expense Tracker server on FastMCP Cloud requires authentication, the client configures `OAuth` with PKCE public-client metadata and persistent disk token storage:

```python
OAUTH_TOKEN_DIR = Path(__file__).resolve().parent / ".oauth-tokens"
OAUTH_TOKEN_STORE = FileTreeStore(
    data_directory=OAUTH_TOKEN_DIR,
    key_sanitization_strategy=FileTreeV1KeySanitizationStrategy(OAUTH_TOKEN_DIR),
    collection_sanitization_strategy=FileTreeV1CollectionSanitizationStrategy(OAUTH_TOKEN_DIR),
)

SERVERS = {
    # ...
    "expense": {
        "transport": "streamable_http",
        "url": "https://shubham-nagar.fastmcp.app/mcp",
        "auth": OAuth(
            "https://shubham-nagar.fastmcp.app/mcp",
            token_storage=OAUTH_TOKEN_STORE,
            additional_client_metadata={"token_endpoint_auth_method": "none"},
        ),
    },
    # ...
}
```

- **`token_endpoint_auth_method="none"`**: Uses OAuth 2.1 Dynamic Client Registration with PKCE (no static client secret needed).
- **`FileTreeStore` (`.oauth-tokens/`)**: Saves the issued OAuth tokens locally so you only sign in once in your browser; future runs of both `mcp_client.py` and `mcp_client_streamlit.py` reuse the cached tokens automatically.
- **`.gitignore` Protection**: `.oauth-tokens/` is ignored in [.gitignore](.gitignore) so credentials are never committed to Git.

**FastMCP Cloud OAuth Consent Screen (Granting Access to Local Client):**

![OAuth Consent Prompt](images/oauth_consent_prompt.png)

**OAuth Callback Completed (`Authentication successful`):**

![OAuth Authentication Successful](images/oauth_auth_successful.png)

## Building the CLI MCP Client ([mcp_client.py](mcp_client.py))

[mcp_client.py](mcp_client.py) demonstrates the end-to-end asynchronous MCP client lifecycle in Python:

1. **Load Environment & OAuth Store**: Calls `load_dotenv()` and initializes `OAUTH_TOKEN_STORE`.
2. **Connect Servers & Discover Tools**: Calls `await client.get_tools()` to gather all 11 tools across `"math"`, `"expense"`, and `"manim-server"`, indexing them into `named_tools`.
3. **Bind Tools to Gemini**: Initializes `ChatGoogleGenerativeAI(model="gemini-2.5-flash")` and calls `llm.bind_tools(tools)`.
4. **Normalize Gemini Content Blocks (`_extract_text`)**: Gemini responses can return either plain strings or structured lists of content blocks (`{"type": "text", "text": "..."}` with signature metadata). `_extract_text()` extracts only readable text for clean output.
5. **Handle Normal Reply vs. Tool Calls**:
   - If `response.tool_calls` is empty, print `_extract_text(response.content)`.
   - Otherwise, execute each requested tool via `await named_tools[selected_tool].ainvoke(selected_tool_args)`, wrap outputs in `ToolMessage(tool_call_id=..., content=json.dumps(result))`, and invoke `llm_with_tools.ainvoke([prompt, response, *tool_messages])` for the final answer.

### Code Walkthrough ([mcp_client.py](mcp_client.py))

```python
import asyncio
from pathlib import Path
from langchain_mcp_adapters.client import MultiServerMCPClient
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import ToolMessage
from fastmcp.client.auth import OAuth
from key_value.aio.stores.filetree import (
    FileTreeStore,
    FileTreeV1CollectionSanitizationStrategy,
    FileTreeV1KeySanitizationStrategy,
)
import json

load_dotenv()

OAUTH_TOKEN_DIR = Path(__file__).resolve().parent / ".oauth-tokens"
OAUTH_TOKEN_STORE = FileTreeStore(
    data_directory=OAUTH_TOKEN_DIR,
    key_sanitization_strategy=FileTreeV1KeySanitizationStrategy(OAUTH_TOKEN_DIR),
    collection_sanitization_strategy=FileTreeV1CollectionSanitizationStrategy(OAUTH_TOKEN_DIR),
)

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
        "transport": "streamable_http",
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


def _extract_text(content) -> str:
    """Extract readable text from either a plain string or Gemini content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block if isinstance(block, str) else block.get("text", "")
            for block in content
            if isinstance(block, str) or (isinstance(block, dict) and block.get("type") == "text")
        )
    return "" if content is None else str(content)


async def main():
    client = MultiServerMCPClient(SERVERS)
    tools = await client.get_tools()

    named_tools = {tool.name: tool for tool in tools}
    print("Available tools:", named_tools.keys())

    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    llm_with_tools = llm.bind_tools(tools)

    prompt = "Draw a triangle rotating in place using the manim tool."
    response = await llm_with_tools.ainvoke(prompt)

    if not getattr(response, "tool_calls", None):
        print("\nLLM Reply:", _extract_text(response.content))
        return

    tool_messages = []
    for tc in response.tool_calls:
        selected_tool = tc["name"]
        selected_tool_args = tc.get("args") or {}
        selected_tool_id = tc["id"]

        result = await named_tools[selected_tool].ainvoke(selected_tool_args)
        tool_messages.append(ToolMessage(tool_call_id=selected_tool_id, content=json.dumps(result)))

    final_response = await llm_with_tools.ainvoke([prompt, response, *tool_messages])
    print(f"Final response: {_extract_text(final_response.content)}")


if __name__ == "__main__":
    asyncio.run(main())
```

### Command to Run the CLI Client

```bash
uv run .\mcp_client.py
```

**Expected Output (All 11 Tools Discovered Across `math`, `expense`, and `manim-server`):**

```text
Available tools: dict_keys(['add', 'subtract', 'multiply', 'divide', 'modulo', 'power', 'add_expense', 'list_expenses', 'summarize', 'execute_manim_code', 'cleanup_manim_temp_dir'])
```

## Building the Streamlit GUI & Live Demo ([mcp_client_streamlit.py](mcp_client_streamlit.py))

[mcp_client_streamlit.py](mcp_client_streamlit.py) wraps the multi-server MCP client inside an interactive Streamlit chat app (`MCP Chat`):

- **One-Time Initialization (`st.session_state`)**: Initializes `ChatGoogleGenerativeAI(model="gemini-2.5-flash")`, connects `MultiServerMCPClient(SERVERS)`, caches `tools` / `tool_by_name`, binds tools (`llm_with_tools`), and creates conversation history with `SystemMessage`.
- **Date-Aware System Prompt (`_build_system_prompt`)**: Injects `date.today().isoformat()` so relative queries like `"last week"` or `"today"` resolve accurately to real dates when calling `list_expenses` or `add_expense`.
- **Multi-Round Tool Loop (`_run_turn`)**: Executes tool calls inside a single `asyncio.run(...)` call per user message (up to `max_rounds=5`), records each `AIMessage(tool_calls=...)` and `ToolMessage` in history, and captures tool names, arguments, and JSON outputs.
- **Clean UI & Tool Inspection**: Renders only human prompts and clean final assistant replies in chat bubbles while showing executed tool calls inside a collapsible `Tools used (...)` expander.

### Code Walkthrough ([mcp_client_streamlit.py](mcp_client_streamlit.py))

```python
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

# ... OAUTH_TOKEN_STORE and SERVERS setup ...

def _build_system_prompt() -> str:
    """Build system instructions with today's date so relative date queries resolve accurately."""
    return (
        f"Today's date is {date.today().isoformat()}. "
        "You have access to tools (local math, remote expense tracker, and manim). "
        "When you choose to call a tool, do not narrate status updates. "
        "Only call cleanup_manim_temp_dir when the user explicitly asks to delete temporary files. "
        "After tools run, return only a concise final answer."
    )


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

    final = await llm.ainvoke(messages)
    text = _extract_text(final.content).strip() or "Completed tool calls, but no summary text was returned."
    messages.append(AIMessage(content=text))
    return messages, text, executed_tools
```

### Command to Run the Streamlit App

```bash
uv run streamlit run mcp_client_streamlit.py
```

### Live Demo Screenshots

**Initial Streamlit Chat Interface (`MCP Chat`):**

![Streamlit MCP Chat Home](images/streamlit_mcp_chat_home.png)

**Normal Conversational Response (`Hi` without Tool Calls):**

![Streamlit Normal Chat](images/streamlit_normal_chat_hi.png)

**Live MCP Execution Spinner (`Thinking and calling MCP tools...`):**

![Streamlit Calling MCP Tools Spinner](images/streamlit_calling_mcp_tools_spinner.png)

**Querying Last Week's Expenses via Remote `list_expenses` Tool:**

![Streamlit List Last Week Expenses](images/streamlit_expense_list_last_week_empty.png)

**Adding a New Expense via Remote `add_expense` Tool (`Online Course` of Rs 500):**

![Streamlit Add Expense](images/streamlit_expense_add_online_course.png)

**Listing All Saved Expenses via Remote `list_expenses` Tool:**

![Streamlit List All Expenses](images/streamlit_expense_list_all.png)

## Manim Circle Animation Demo & Output

Prompting **MCP Chat** with `"Make an animated video of circle using manim"` triggers `execute_manim_code` on the connected `manim-server` with the following Manim scene code:

```python
from manim import *

class CircleScene(Scene):
    def construct(self):
        circle = Circle(radius=2, color=BLUE)
        self.play(Create(circle))
        self.play(circle.animate.set_fill(BLUE, opacity=0.5))
        self.wait()
```

**Streamlit Invoking `execute_manim_code` to Render the Circle Animation:**

![Streamlit Manim Circle Animation](images/streamlit_manim_circle_animation.png)

**Rendered Manim Circle Animation Output (`images/CircleScene.mp4`):**

<video src="images/CircleScene.mp4" controls width="720"></video>

- Direct video file: [Watch CircleScene.mp4](images/CircleScene.mp4)

## Summary & Next Steps

- **Summary**: Throughout this tutorial, you built and ran:
  - **Local Math Server ([math_server.py](math_server.py))**: 6 async arithmetic tools over `stdio`.
  - **CLI MCP Client ([mcp_client.py](mcp_client.py))**: Unified multi-server connection (`math`, protected remote `expense` with `OAuth` + `FileTreeStore`, and `manim-server`), Gemini tool binding, and `ToolMessage` execution.
  - **Streamlit Chat UI ([mcp_client_streamlit.py](mcp_client_streamlit.py))**: Date-aware multi-round agent loop, expandable tool-call logs, remote expense management, and Manim video generation.
- **Next Steps**: With the core MCP series (**Why**, **What**, and **How** — servers and clients) complete, the next natural progression is orchestrating MCP tools inside **LangGraph** workflows for advanced patterns such as memory, human-in-the-loop approval, sampling, and elicitation.

## Key Takeaways

- **`MultiServerMCPClient` Unifies Local & Remote Servers**: A single `SERVERS` dictionary connects local `stdio` servers ([math_server.py](math_server.py), `manim_server.py`) and remote `streamable_http` servers (`https://shubham-nagar.fastmcp.app/mcp`) simultaneously.
- **Persistent OAuth for Protected Remote MCP Servers**: FastMCP `OAuth` (`token_endpoint_auth_method="none"`) paired with `FileTreeStore` caches tokens in `.oauth-tokens/` (excluded via [.gitignore](.gitignore)), so you authorize in the browser once and stay authenticated across CLI and Streamlit runs.
- **Gemini Tool Binding & Content Normalization**: `ChatGoogleGenerativeAI(model="gemini-2.5-flash").bind_tools(tools)` handles tool selection, while `_extract_text()` extracts clean text from Gemini's structured content blocks.
- **Multi-Round `ToolMessage` Loop & UI Visibility**: `_run_turn()` executes tools sequentially in one async event loop per turn and surfaces tool names, arguments, and JSON payloads in a collapsible `Tools used` panel.

## Conclusion

Building your own **MCP Client** completes the end-to-end Model Context Protocol picture — connecting everything covered across **Why**, **What**, and **How**. By combining `MultiServerMCPClient`, FastMCP `OAuth` token caching, Gemini's `bind_tools` + `ToolMessage` loop, and a **Streamlit** frontend ([mcp_client_streamlit.py](mcp_client_streamlit.py)), you can interact seamlessly with local math tools, authenticated cloud expense databases, and Manim animation rendering from one extensible chat interface.
