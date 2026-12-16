# 🔌 Model Context Protocol (MCP): From First Principles to Remote Servers & Multi-Server AI Clients

An end-to-end, hands-on masterclass repository covering the **Model Context Protocol (MCP)** — organized around the **Why**, **What**, and **How** of building interoperable AI systems using **JSON-RPC 2.0**, **FastMCP**, **FastAPI**, **FastMCP Cloud**, **Claude Desktop**, **LangChain MCP Adapters**, **Google Gemini**, **OAuth 2.1**, and **Streamlit**.

Progressing from foundational theory and protocol internals (`N × M → N + M`, Host–Client–Server architecture, session lifecycle) to building and deploying production-style applications — including a **Local SQLite Expense Tracker & FastAPI MCP Bridge**, a **Remote Async Expense Tracker on FastMCP Cloud with Local Proxy**, and a **Multi-Server AI Chatbot UI (`MCP Chat`)** connecting Math, Cloud Expenses, and Manim animations.

---

## 📌 Table of Contents

- [Architectural Overview](https://github.com/shubhamnagar234/ModelContextProtocol#-architectural-overview)
- [Repository Structure](https://github.com/shubhamnagar234/ModelContextProtocol#-repository-structure)
- [8-Module Comprehensive Deep Dive](https://github.com/shubhamnagar234/ModelContextProtocol#-8-module-comprehensive-deep-dive)
  - [01. Introduction to MCP](https://github.com/shubhamnagar234/ModelContextProtocol#01-introduction-to-mcp)
  - [02. The Why MCP](https://github.com/shubhamnagar234/ModelContextProtocol#02-the-why-mcp)
  - [03. The MCP Architecture](https://github.com/shubhamnagar234/ModelContextProtocol#03-the-mcp-architecture)
  - [04. The MCP Lifecycle](https://github.com/shubhamnagar234/ModelContextProtocol#04-the-mcp-lifecycle)
  - [05. How to Connect MCP Servers to Claude Desktop](https://github.com/shubhamnagar234/ModelContextProtocol#05-how-to-connect-mcp-servers-to-claude-desktop)
  - [06. How to Build Local MCP Servers](https://github.com/shubhamnagar234/ModelContextProtocol#06-how-to-build-local-mcp-servers)
  - [07. How to Build & Deploy Remote MCP Servers](https://github.com/shubhamnagar234/ModelContextProtocol#07-how-to-build--deploy-remote-mcp-servers)
  - [08. How to Build MCP Clients](https://github.com/shubhamnagar234/ModelContextProtocol#08-how-to-build-mcp-clients)
- [Featured Showcase Projects](https://github.com/shubhamnagar234/ModelContextProtocol#-featured-showcase-projects)
- [Technology & Integration Matrix](https://github.com/shubhamnagar234/ModelContextProtocol#-technology--integration-matrix)
- [Getting Started Locally](https://github.com/shubhamnagar234/ModelContextProtocol#-getting-started-locally)
- [Environment Configuration (.env & OAuth)](https://github.com/shubhamnagar234/ModelContextProtocol#-environment-configuration-env--oauth)
- [Production Best Practices for MCP Systems](https://github.com/shubhamnagar234/ModelContextProtocol#-production-best-practices-for-mcp-systems)
- [Contributing & License](https://github.com/shubhamnagar234/ModelContextProtocol#-contributing--license)

---

## 🏛 Architectural Overview

```text
┌────────────────────────────────────────────────────────────────────────────┐
│                        MCP Host & Client Layer                             │
│   Claude Desktop  │  Custom CLI Client (mcp_client.py)  │  Streamlit UI   │
│   + LLM Brain: Google Gemini 2.5 Flash (bind_tools + ToolMessage loop)     │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     │
                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│                     MCP Session & Data Layer (JSON-RPC 2.0)                │
│  - Lifecycle: initialize → initialized → operation → shutdown              │
│  - Primitives: Tools (Actions) • Resources (Read-Only Data) • Prompts      │
│  - Operations: tools/list, tools/call, resources/read, prompts/get         │
│  - Security: FastMCP OAuth 2.1 (PKCE) + FileTreeStore Token Caching        │
└──────────────┬──────────────────────────────────────────┬──────────────────┘
               │                                          │
      ┌────────┴────────┐                        ┌────────┴────────┐
      ▼                 ▼                        ▼                 ▼
┌──────────────────────────────┐        ┌────────────────────────────────────┐
│    Local Transport (STDIO)   │        │  Remote Transport (Streamable HTTP)│
│  - Local Subprocess Pipes    │        │  - HTTP POST + SSE Streaming       │
│  - Low Latency (Same Machine)│        │  - Scalable Multi-Client Endpoints │
│  - FastMCP.as_proxy Bridge   │        │  - FastMCP Cloud Hosting           │
└──────────────┬───────────────┘        └─────────────────┬──────────────────┘
               │                                          │
               ▼                                          ▼
┌──────────────────────────────┐        ┌────────────────────────────────────┐
│     Local MCP Servers        │        │        Remote MCP Servers          │
│  - Arithmetic (math_server)  │        │  - Cloud Expense Tracker (aiosqlite│
│  - Expense Tracker (sqlite3) │        │    + FastMCP Cloud / MCP Proxy)    │
│  - FastAPI -> FastMCP Bridge │        │  - Google Drive Connector          │
│  - Manim Animation & FS      │        │  - X (Twitter) & AccuWeather       │
└──────────────────────────────┘        └────────────────────────────────────┘
```

---

## 📂 Repository Structure

```text
ModelContextProtocol/
├── 01_Introduction_to_MCP/                           # Series trailer, USB-C analogy & newsletter workflow
│   ├── images/                                       # Conceptual diagrams & workflow visuals
│   └── README.md
├── 02_The_Why_MCP/                                   # LLM adoption waves, N×M integration problem & N+M solution
│   ├── images/                                       # Architecture & comparison diagrams
│   └── README.md
├── 03_The_MCP_Architecture/                          # Host, Client, Server, Primitives, JSON-RPC 2.0 & Transports
│   ├── images/                                       # Protocol & transport layer diagrams
│   └── README.md
├── 04_The_MCP_Lifecycle/                             # Initialization, negotiation, operation, shutdown & pings
│   ├── images/                                       # Session sequence & lifecycle diagrams
│   └── README.md
├── 05_How_to_connect_MCP_Servers_to_Claude_Desktop/  # Claude Desktop setup + 4 local & remote MCP servers
│   ├── images/                                       # Config, connector & live demo screenshots
│   └── README.md
├── 06_How_to_Build_Local_MCP_Servers/                # Local FastMCP servers, SQLite tracker & FastAPI bridge
│   ├── images/                                       # Inspector, Claude Desktop & Swagger screenshots
│   ├── src/
│   ├── categories.json                               # Expense categories resource payload
│   ├── demo.py                                       # Basic roll_dice & add_numbers demo server
│   ├── main.py                                       # Local SQLite Expense Tracker MCP server
│   ├── server.py                                     # FastAPI Expense Tracker + FastMCP.from_fastapi
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .gitignore
│   └── README.md
├── 07_How_to_Build_and_Deploy_Remote_MCP_Servers/    # Remote HTTP servers, FastMCP Cloud, aiosqlite & proxy
│   ├── images/                                       # Cloud deployment, inspector & Claude connector screenshots
│   ├── src/
│   ├── categories.json                               # Expense categories resource payload
│   ├── test.py                                       # Simple remote calculator & info://server MCP server
│   ├── main.py                                       # Async aiosqlite Remote Expense Tracker MCP server
│   ├── proxy.py                                      # Local STDIO proxy bridging remote server via FastMCP.as_proxy
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .gitignore
│   └── README.md
├── 08_How_to_Build_MCP_Clients/                      # Custom CLI & Streamlit multi-server MCP clients + OAuth
│   ├── images/                                       # OAuth flow, Streamlit chat screenshots & CircleScene.mp4
│   ├── src/
│   ├── math_server.py                                # Local 6-tool arithmetic MCP server (stdio)
│   ├── mcp_client.py                                 # Async CLI MCP client (LangChain + Gemini + OAuth)
│   ├── mcp_client_streamlit.py                       # Interactive Streamlit MCP Chat UI across 3 servers
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── .gitignore
│   └── README.md
├── LICENSE                                           # MIT License
└── README.md                                         # Master Repository Documentation
```

---

## 🔍 8-Module Comprehensive Deep Dive

### [01. Introduction to MCP](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/01_Introduction_to_MCP)

- **Core Concepts**: Model Context Protocol overview, the USB-C analogy for AI applications, and real-world agent automation.
- **Description**: Introduces the **Why – What – How** trilogy and previews an end-to-end AI-powered newsletter generation workflow built with Claude Desktop and MCP tools.
- **Key Highlights**:
  - What MCP enables across Google Calendar, Notion, Figma, enterprise databases, and 3D tools like Blender.
  - How structured MCP workflows connect research, drafting, editing, and design phases into one seamless pipeline.

---

### [02. The Why MCP](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/02_The_Why_MCP)

- **Core Concepts**: LLM adoption waves, Context Fragmentation ("Copy-Paste Hell"), Function Calling limits, and `N × M` vs. `N + M` integration complexity.
- **Description**: Traces why raw LLM APIs and bespoke function-calling wrappers create unsustainable maintenance overhead—and how MCP standardizes client–server communication.
- **Key Highlights**:
  - Three waves of LLM adoption (**Pure Wonder**, **Professional Adoption**, **The API Revolution**).
  - Real-world software engineering scenario uniting Jira, GitHub, MySQL, Google Drive, and Slack.
  - Detailed comparisons: **MCP vs. Function/Tool Calling** and **MCP vs. Traditional REST APIs**, explaining how MCP servers shoulder heavy integration lifting.

---

### [03. The MCP Architecture](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/03_The_MCP_Architecture)

- **Core Concepts**: Host–Client–Server triad, MCP Primitives, JSON-RPC 2.0 Data Layer, and Transport Layer (`STDIO`, `HTTP + SSE`).
- **Description**: Breaks down MCP from first principles, explaining why a dedicated 1:1 Client intermediary sits between Host applications and MCP Servers.
- **Key Highlights**:
  - Deep dive into **Tools**, **Resources**, and **Prompts** along with standard operations (`tools/list`, `resources/read`, `prompts/get`).
  - Why **JSON-RPC 2.0** provides a transport-agnostic, lightweight messaging grammar compared to ad-hoc REST endpoints.
  - End-to-end architectural walkthrough connecting hosts to both local and remote servers.

---

### [04. The MCP Lifecycle](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/04_The_MCP_Lifecycle)

- **Core Concepts**: Session Lifecycle, Initialization Handshake, Version & Capability Negotiation, Operational Messaging, and Transport Shutdown.
- **Description**: Explains the exact protocol message sequence that establishes, governs, and closes every MCP session.
- **Key Highlights**:
  - Three-step Initialization handshake (`initialize` request → server capability response → `initialized` notification) and strict ordering rules.
  - Special operational mechanisms: `ping` health checks, JSON-RPC error handling, timeouts, and progress notifications.
  - Practical Claude Desktop + FileSystem log walkthrough showing real JSON-RPC messages on the wire.

---

### [05. How to Connect MCP Servers to Claude Desktop](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/05_How_to_connect_MCP_Servers_to_Claude_Desktop)

- **Core Concepts**: Claude Desktop Connectors vs. `claude_desktop_config.json`, Local `STDIO` Servers, Remote Integrations, and Community Ecosystem.
- **Description**: Begins the practical **How** phase by wiring Claude Desktop directly to four real-world MCP servers—two local and two remote.
- **Servers & Workflows Covered**:
  - **Local File System Server**: Scoped directory access via JSON configuration.
  - **Local Manim MCP Server**: Rendering Python mathematical animations directly from natural language prompts.
  - **Remote Google Drive Connector**: Built-in connector workflow for reading and summarizing cloud files.
  - **X (Twitter) & AccuWeather MCP Servers**: JSON configurations, environment variables (`API_KEY`, `ACCUWEATHER_API_KEY`), and curated awesome-mcp-servers exploration.

---

### [06. How to Build Local MCP Servers](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/06_How_to_Build_Local_MCP_Servers)

- **Core Technology**: `fastmcp`, `fastapi`, `uvicorn`, `sqlite3`, MCP Inspector.
- **Description**: Step-by-step guide to authoring custom Python MCP servers locally using FastMCP, debugging with MCP Inspector, persisting data in SQLite, and bridging FastAPI apps into MCP servers.
- **Sub-Modules & Code**:
  - [demo.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/06_How_to_Build_Local_MCP_Servers/demo.py): Starter FastMCP server (`roll_dice`, `add_numbers`).
  - [main.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/06_How_to_Build_Local_MCP_Servers/main.py): Local **Expense Tracker** backed by SQLite (`add_expense`, `list_expenses`, `summarize`) and a JSON resource (`expense://categories`) powered by [categories.json](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/06_How_to_Build_Local_MCP_Servers/categories.json).
  - [server.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/06_How_to_Build_Local_MCP_Servers/server.py): FastAPI REST app with Swagger UI (`/docs`) automatically converted into an MCP server via `FastMCP.from_fastapi(...)`.

---

### [07. How to Build & Deploy Remote MCP Servers](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/07_How_to_Build_and_Deploy_Remote_MCP_Servers)

- **Core Technology**: `fastmcp`, `aiosqlite`, Streamable HTTP (`http`), FastMCP Cloud (`horizon.prefect.io`), `FastMCP.as_proxy`.
- **Description**: Transitions from local `stdio` servers to globally accessible remote HTTP MCP servers, solving cloud concurrency, storage, and client-connector limits.
- **Sub-Modules & Code**:
  - [test.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/07_How_to_Build_and_Deploy_Remote_MCP_Servers/test.py): Minimal Streamable HTTP calculator server (`add`, `random_number`, `info://server`).
  - [main.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/07_How_to_Build_and_Deploy_Remote_MCP_Servers/main.py): Cloud-deployed async **Expense Tracker** using `aiosqlite` and writable `tempfile.gettempdir()` storage.
  - [proxy.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/07_How_to_Build_and_Deploy_Remote_MCP_Servers/proxy.py): Lightweight local `stdio` proxy (`FastMCP.as_proxy(...)`) bridging remote `/mcp` endpoints into Claude Desktop beyond Free-plan connector limits.

---

### [08. How to Build MCP Clients](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/08_How_to_Build_MCP_Clients)

- **Core Technology**: `fastmcp`, `langchain`, `langchain-mcp-adapters`, `langchain-google-genai` (`gemini-2.5-flash`), `OAuth` + `FileTreeStore`, `streamlit`.
- **Description**: Capstone module: building a custom multi-server MCP client in Python (CLI and Streamlit GUI) capable of calling local and OAuth-protected remote servers together.
- **Sub-Modules & Code**:
  - [math_server.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/08_How_to_Build_MCP_Clients/math_server.py): Local 6-tool FastMCP arithmetic server (`add`, `subtract`, `multiply`, `divide`, `modulo`, `power`).
  - [mcp_client.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/08_How_to_Build_MCP_Clients/mcp_client.py): Asynchronous CLI client connecting `math`, OAuth-protected `expense`, and `manim-server` via `MultiServerMCPClient` + `FileTreeStore`.
  - [mcp_client_streamlit.py](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/08_How_to_Build_MCP_Clients/mcp_client_streamlit.py): Interactive **MCP Chat** Streamlit app with date-aware system prompts, multi-round tool loops, `Tools used` expander, and Manim circle video demo (`images/CircleScene.mp4`).

---

## 💡 Featured Showcase Projects

### 1. 🧰 Multi-Server MCP Chatbot UI (`08_How_to_Build_MCP_Clients`)

- **Overview**: A unified Streamlit chatbot powered by `gemini-2.5-flash` and `MultiServerMCPClient`, orchestrating **11 tools across 3 MCP servers** (Local Math over `stdio`, OAuth-protected Cloud Expense Tracker over `streamable_http`, and Local Manim Animation Renderer over `stdio`).
- **Tech Stack**: Streamlit, LangChain MCP Adapters, `langchain-google-genai`, FastMCP (`OAuth` + `FileTreeStore`), Manim.
- **How to Run**:

  ```bash
  cd 08_How_to_Build_MCP_Clients
  uv sync
  uv run .\mcp_client.py                 # Run CLI client & complete one-time browser OAuth
  uv run streamlit run mcp_client_streamlit.py
  ```

### 2. ☁️ Cloud-Deployed Async Expense Tracker & Local Proxy (`07_How_to_Build_and_Deploy_Remote_MCP_Servers`)

- **Overview**: An async `aiosqlite` Expense Tracker deployed over Streamable HTTP on FastMCP Cloud, paired with a `FastMCP.as_proxy(...)` bridge for local desktop hosts.
- **Tech Stack**: FastMCP, `aiosqlite`, Streamable HTTP, FastMCP Cloud, Claude Desktop Custom Connectors.
- **How to Run**:

  ```bash
  cd 07_How_to_Build_and_Deploy_Remote_MCP_Servers
  uv sync
  uv run fastmcp run main.py --transport http --host 0.0.0.0 --port 8000
  uv run fastmcp dev inspector test.py
  ```

### 3. 💰 Local SQLite Expense Tracker & FastAPI-to-MCP Bridge (`06_How_to_Build_Local_MCP_Servers`)

- **Overview**: A complete local Expense Tracker MCP server with SQLite persistence and category JSON resources, plus an example converting a standard FastAPI CRUD service into an MCP server.
- **Tech Stack**: FastMCP, FastAPI, Uvicorn, SQLite3, MCP Inspector, Claude Desktop.
- **How to Run**:

  ```bash
  cd 06_How_to_Build_Local_MCP_Servers
  uv sync
  uv run fastmcp dev inspector main.py
  uv run uvicorn server:app --reload --port 8000
  ```

### 4. 🖥 Claude Desktop Multi-Server Integration (`05_How_to_connect_MCP_Servers_to_Claude_Desktop`)

- **Overview**: Practical setup connecting Claude Desktop to local **File System** & **Manim** servers alongside remote **Google Drive**, **X (Twitter)**, and **AccuWeather** integrations.

---

## 🛠 Technology & Integration Matrix

| Category                         | Supported Technologies & Libraries                                                                                                                                   |
| :------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Protocol & Spec**              | [Model Context Protocol (MCP)](https://modelcontextprotocol.io/), JSON-RPC 2.0, STDIO, Streamable HTTP, SSE                                                          |
| **MCP Frameworks & Tools**       | [FastMCP](https://gofastmcp.com/), MCP Inspector, FastMCP Cloud (`fastmcp.cloud` / `horizon.prefect.io`)                                                             |
| **Client & Agent Orchestration** | [LangChain](https://www.langchain.com/), [LangChain MCP Adapters](https://github.com/langchain-ai/langchain-mcp-adapters), `MultiServerMCPClient`                    |
| **LLMs & Hosts**                 | [Google Gemini](https://ai.google.dev/) (`gemini-2.5-flash` via `langchain-google-genai`), OpenAI (`langchain-openai`), [Claude Desktop](https://claude.ai/download) |
| **Authentication & State**       | FastMCP `OAuth` (OAuth 2.1 + PKCE), `FileTreeStore` (`.oauth-tokens/`)                                                                                               |
| **Web Frameworks & Persistence** | [FastAPI](https://fastapi.tiangolo.com/), Uvicorn, SQLite3, `aiosqlite`, [Streamlit](https://streamlit.io/)                                                          |
| **Package & Env Management**     | [uv](https://docs.astral.sh/uv/), `pyproject.toml`, `python-dotenv`                                                                                                  |
| **External Integrations**        | [Manim Community](https://www.manim.community/), FileSystem MCP, Google Drive, Twitter/X, AccuWeather                                                                |

---

## 🚀 Getting Started Locally

### 1. Clone the Repository

```bash
git clone https://github.com/shubhamnagar234/ModelContextProtocol.git
cd ModelContextProtocol
```

### 2. Install `uv` (Recommended Package Manager)

```bash
pip install uv
```

### 3. Sync Any Coding Module (`06`, `07`, or `08`)

Each practical module (`06`, `07`, `08`) has its own isolated `pyproject.toml` and `uv.lock`:

```bash
# Example: Module 08 (Multi-Server CLI & Streamlit MCP Client)
cd 08_How_to_Build_MCP_Clients
uv sync
```

_(Note: `uv run ...` automatically manages `.venv/` for each module without manual activation.)_

---

## 🔑 Environment Configuration (`.env` & OAuth)

For **Module 08 (`08_How_to_Build_MCP_Clients`)**, create a `.env` file inside `08_How_to_Build_MCP_Clients/`:

```env
# Required for ChatGoogleGenerativeAI (gemini-2.5-flash)
GOOGLE_API_KEY="your-google-gemini-api-key"

# Optional if switching models to ChatOpenAI
OPENAI_API_KEY="your-openai-api-key"
```

> **Note on OAuth & Community Servers:**
>
> - Connecting to protected FastMCP Cloud endpoints triggers a one-time browser OAuth prompt and caches tokens locally in `.oauth-tokens/` (already excluded in `.gitignore`).
> - Third-party servers in **Module 05** (such as Twitter/X or AccuWeather) use their respective developer API keys inside `claude_desktop_config.json`.

---

## 🛡 Production Best Practices for MCP Systems

- **Keep Secrets & Tokens Out of Git**: Never commit `.env` files, API keys, `claude_desktop_config.json` credentials, or `.oauth-tokens/`. Maintain strict `.gitignore` rules per module.
- **Keep `STDIO` Pure JSON-RPC**: In local `stdio` MCP servers, never write debug logs to `stdout` (always log to `sys.stderr`) and detach child subprocess `stdin` (`stdin=subprocess.DEVNULL`) so external binaries like Manim or FFmpeg cannot interfere with the JSON-RPC stream.
- **Use Non-Blocking Async I/O on Remote Servers**: Replace synchronous database calls (`sqlite3`) with async drivers (`aiosqlite`) so concurrent clients do not block the event loop.
- **Use Persistent External Storage in Cloud Deployments**: Cloud container temp directories (`tempfile.gettempdir()`) solve read-only filesystem errors but are ephemeral across restarts; back multi-user production servers with a persistent database and strict authentication/user isolation.
- **Guard Custom Agent Tool Loops**: Enforce tool execution timeouts (`asyncio.wait_for`), bounded reasoning rounds (`max_rounds`), and clear system prompts (including current date context) so LLM clients fail gracefully and resolve relative queries accurately.

---

## 🤝 Contributing & License

Contributions, feedback, and improvements are warmly welcomed! Feel free to fork the repository, open an issue, or submit a pull request.

This project is licensed under the MIT License — see the [LICENSE](https://github.com/shubhamnagar234/ModelContextProtocol/blob/main/LICENSE) file for complete details.

Crafted with ❤️ by **Shubham Nagar**
