# How to Build Local MCP Servers

## Overview

In this tutorial, we continue our MCP (Model Context Protocol) series and show you how to build your own MCP server from scratch. We focus on creating a local Expense Tracker MCP server that can integrate with chatbot clients like Claude Desktop, so you can manage expenses using natural language commands.

You’ll see how to:

- Set up the environment and install dependencies
- Write and run Python code with FastMCP (a beginner-friendly layer over the MCP SDK)
- Create MCP tools like add, list, and summarize expenses
- Connect the server with Claude Desktop for real interaction
- Debug using MCP Inspector
- Store and manage expenses with an SQLite database
- Add features like date-range filtering and category consistency

Along the way, we explain the MCP ecosystem, the difference between the official SDK and FastMCP, and why FastMCP makes development easier. We also show how to enforce categories with JSON resources and even convert a FastAPI app into an MCP server — a big advantage for businesses building multi-platform apps.

By the end of this tutorial, you’ll have a working expense tracker MCP server and a clear roadmap to turn it into a production-ready remote server.

## Project Goal: Local Expense Tracker MCP Server

The goal for this tutorial is to build a local Expense Tracker MCP server. This project aims to allow users to manage their expenses using natural language through chatbot clients like Claude Desktop, rather than relying on cumbersome forms in traditional apps.

### Plan of Action

- **Demo Server Setup**: Begin by building a basic "demo" MCP server (similar to a calculator) to master the installation, execution, and integration processes with Claude Desktop.
- **Incremental Development**: Build the final Expense Tracker server in stages, adding basic features first and expanding functionalities through three to four iterations.
- **Local Execution**: The server will run locally on the machine, communicating with the chatbot client via `stdio` transport.

By the end of this tutorial, you will have a functional, locally hosted Expense Tracker tool, which serves as a foundation for a future remote, production-ready server.

**Local Expense Tracker MCP Server Architecture & Action Plan:**

![Local Expense Tracker MCP Server](images/local_expense_tracker_mcp.png)

## Natural Language Expense Tracking Demo

This tutorial demonstrates the Expense Tracker MCP server integrated with Claude Desktop to manage finances using natural language. The process highlights how the AI assistant handles data entry, retrieval, and summarization without manual form-filling:

- **Adding Expenses**: By typing a natural language command like `"Add an expense: cab ride to Jaipur last Sunday of fare Rs 500"` or `"Add an expense: groceries of Rs 300"`, the assistant automatically extracts the amount, category, and date (even inferring today's date when omitted) to record it in the database.

  **Adding a Travel Expense via Natural Language (`add_expense`):**

  ![Adding Cab Expense in Claude Desktop](images/claude_expense_add_cab_result.png)

  **Adding a Groceries Expense with Inferred Date (`add_expense`):**

  ![Adding Groceries Expense in Claude Desktop](images/claude_expense_add_groceries_result.png)

- **Retrieving Expenses**: The user can request specific data, such as `"Show me all the expenses of December 2026"`. The server processes this request, determines the date range (`2026-12-01` to `2026-12-31`), and displays the information in a clear, tabular format.

  **Retrieving Filtered Expenses in a Markdown Table (`list_expenses`):**

  ![Listing December 2026 Expenses in Claude Desktop](images/claude_expense_list_december_result.png)

- **Summarizing Expenses**: The server can handle analytical queries, such as summarizing total spending on a specific category (e.g., `"Transport"` or `"Groceries"`) within a defined timeframe.

## Official MCP SDK vs. FastMCP

The development of the Model Context Protocol (MCP) ecosystem began in late 2023 with the release of the official Python SDK by Anthropic. Understanding the difference between the official SDK and FastMCP is key to navigating MCP development:

1. **MCP SDK (The Low-Level Foundation)**
   - **Purpose**: The official SDK provides the foundational implementation of the MCP protocol, including `mcp.server`, `mcp.client`, and `mcp.cli` for command-line interactions.
   - **Challenge**: The early versions of the SDK were highly verbose and required significant boilerplate code, making it difficult for beginners to build even simple servers.
2. **FastMCP (The Developer-Friendly Abstraction)**
   - **Origin**: Created by Jeremiah Lowin (CEO of Prefect), FastMCP was developed to simplify the development process.
   - **Approach**: It acts as a layer of abstraction over the official SDK. By using decorators (e.g., `@mcp.tool`), developers can transform standard Python functions into MCP tools with minimal code.
3. **Ecosystem Analogy**
   - Comparing this relationship to the Python web development landscape:
     - **WSGI** is equivalent to the **MCP SDK** (a necessary but complex protocol specification).
     - **Flask** is equivalent to **FastMCP** (a developer-friendly framework built on top of the underlying protocol).

In summary, while the MCP SDK provides the necessary low-level rules, FastMCP is currently the preferred approach for developers due to its ease of use and reduced boilerplate requirements.

### Evolution & Code Comparison (MCP SDK vs. FastMCP)

- **1. Birth of MCP (2023–2024)**: Anthropic introduced MCP with the official Python SDK (`mcp`) as the reference implementation (`mcp.server` for building servers, `mcp.client` for clients, and `mcp.cli` for debugging/testing).
- **2. Developer Friction & FastMCP 1.x (2024)**: The raw SDK required manual `list_tools`, `call_tool`, `list_prompts` handlers and explicit JSON schemas, leading to FastMCP (`mcp.server.fastmcp`) as a decorator-driven, type-hint-aware helper inside the SDK:

  **Raw Official MCP SDK (`demo-sdk`):**

  ```python
  import asyncio
  from typing import Any
  import mcp.server.stdio
  import mcp.types as types
  from mcp.server.lowlevel import Server, NotificationOptions
  from mcp.server.models import InitializationOptions

  server = Server("demo-sdk")

  # --- List tools ---
  @server.list_tools()
  async def list_tools() -> list[types.Tool]:
      return [
          types.Tool(
              name="add",
              description="Add two numbers",
              inputSchema={
                  "type": "object",
                  "properties": {
                      "a": {"type": "number"},
                      "b": {"type": "number"},
                  },
                  "required": ["a", "b"],
              },
          )
      ]

  # --- Call tools ---
  @server.call_tool()
  async def call_tool(name: str, arguments: dict[str, Any]):
      if name == "add":
          result = arguments["a"] + arguments["b"]
          return [types.TextContent(type="text", text=str(result))]
      raise ValueError(f"Unknown tool: {name}")

  # --- Run server (stdio transport) ---
  async def main():
      async with mcp.server.stdio.stdio_server() as (r, w):
          await server.run(
              r,
              w,
              InitializationOptions(
                  server_name="demo-sdk",
                  server_version="0.1.0",
                  capabilities=server.get_capabilities(
                      notification_options=NotificationOptions(),
                      experimental_capabilities={},
                  ),
              ),
          )

  if __name__ == "__main__":
      asyncio.run(main())
  ```

  **FastMCP 1.x (`mcp.server.fastmcp`):**

  ```python
  from mcp.server.fastmcp import FastMCP

  mcp = FastMCP("Demo")

  @mcp.tool()
  def add(a: int, b: int) -> int:
      return a + b
  ```

- **3. FastMCP Breaks Out (2025)**: To keep the official SDK minimal and spec-focused while letting FastMCP evolve faster (QoL APIs, transports, integrations), **FastMCP 2.x** was released as a standalone package (highly compatible with 1.x, though it may diverge over time):

  ```bash
  pip install fastmcp
  fastmcp version
  ```

  ```python
  from fastmcp import FastMCP
  ```

- **4. Where Things Stand**:
  - **MCP SDK (`mcp`)**: Official, spec-compliant, and stable (`pip install mcp[cli]`).
  - **MCP CLI (`mcp ...`)**: Ships with the official SDK to inspect, debug, and test servers.
  - **FastMCP 2.x (`fastmcp`)**: Standalone, community-driven, fast-evolving, and ideal for rapid prototypes, teaching, and developer ergonomics.

## Environment Setup & Dependencies

Follow these steps to prepare your environment for the Expense Tracker MCP server:

- **Install `uv`**: Ensure `uv` is installed on your machine before creating the project.
- **Initialize Project Directory**: Create a dedicated project folder (e.g., `fastmcp-demo-server` for the basic demo, or `expense-tracker-mcp-server`) and open it in VS Code.
- **Initialize `uv`**: In the project terminal, run `uv init .` to generate the project files, including `main.py` where the primary code will reside.
- **Install Dependencies**: Use the `uv` tool to install FastMCP with the command `uv add fastmcp`.
- **Verify Installation**: Confirm the installation by running `uv run fastmcp version` (since `uv add` installs FastMCP inside the project's `.venv`, prefixing with `uv run` or activating `.venv` first avoids `"fastmcp is not recognized"` errors), showing the FastMCP version, MCP version, Python path, and platform information.

```bash
uv init .
uv add fastmcp
uv run fastmcp version
```

_(Alternatively, activate the virtual environment first — `.venv\Scripts\Activate.ps1` on Windows PowerShell or `source .venv/bin/activate` on macOS/Linux — and then run `fastmcp version`.)_

**Initialize Project (`uv init .`) and Install FastMCP (`uv add fastmcp`):**

![uv init and uv add fastmcp](images/uv_init_and_add_fastmcp.png)

**Verify FastMCP Installation (`uv run fastmcp version`):**

![FastMCP Version Output](images/fastmcp_version.png)

## Writing Basic MCP Tools

Create functional MCP tools using FastMCP by following these steps:

- **Server Initialization**: Create an MCP server instance using the `FastMCP` class.
- **Define Functions**: Write standard Python functions for the desired logic, such as `roll_dice` (which takes an integer input to determine how many dice to roll) and `add_numbers` (which takes two numbers as input).
- **Register Tools**: Apply the `@mcp.tool` decorator above each function to transform the standard Python function into an MCP tool.
- **Execution**: Use the `mcp.run()` command to start the server, making these tools accessible to integrated clients.

**Example Server Code (`demo.py`):**

```python
import random
from fastmcp import FastMCP

# Create a FastMCP server instance
mcp = FastMCP(name="Demo Server")

@mcp.tool
def roll_dice(n_dice: int = 1) -> list[int]:
    """Roll n_dice 6-sided dice and return the results."""
    return [random.randint(1, 6) for _ in range(n_dice)]

@mcp.tool
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b

if __name__ == "__main__":
    mcp.run()
```

**Run the Demo Server Directly:**

```bash
uv run fastmcp run demo.py
```

**Running the Demo Server Directly (`uv run fastmcp run demo.py`):**

![Running Demo Server with FastMCP](images/fastmcp_run_demo_server.png)

## Debugging with MCP Inspector

The MCP Inspector is a powerful debugging tool provided by Anthropic that acts like Postman for MCP servers, allowing you to test and troubleshoot your server's functionality before integrating it into a client like Claude Desktop.

**How to Use the MCP Inspector:**

- **Launch the Inspector**: Run the server in debug mode from inside your project folder using `uv run fastmcp dev inspector demo.py` (or `main.py` for the Expense Tracker):

  ```bash
  uv run fastmcp dev inspector demo.py
  ```

  _(Note: FastMCP 4.x uses the `inspector` subcommand; older FastMCP 2.x used `uv run fastmcp dev demo.py`.)_

- **Connect**: Open the provided MCP Inspector interface in your browser. Ensure the transport type is set to `stdio` (since the server and client are on the same machine) and click **Connect**.
- **Test Tools**:
  - Click on the **Tools** tab and select **List Tools** to see your available functions (e.g., `roll_dice`, `add_numbers`).
  - Invoke a tool by clicking on it, providing the necessary arguments, and clicking **Run Tool**.
- **Monitor Communication**: Use the **History** panel to view the underlying JSON-RPC messages exchanged between the server and the inspector. This helps you track requests, tool calls, and responses in real time.

**1. Server Connected via `stdio` Transport:**

![MCP Inspector Connected to Demo Server](images/demo_inspector_connected.png)

**2. Listing Registered Tools (`Add Numbers` and `Roll Dice`):**

![MCP Inspector Tools List](images/demo_inspector_tools_list.png)

**3. Entering Arguments for `Add Numbers` (`a = 4`, `b = 5`):**

![Testing Add Numbers Input in MCP Inspector](images/demo_inspector_add_numbers_input.png)

**4. Inspecting `Add Numbers` Structured Output (`result: 9`):**

![Add Numbers Tool Result in MCP Inspector](images/demo_inspector_add_numbers_result.png)

**5. Entering Arguments for `Roll Dice` (`n_dice = 1`):**

![Testing Roll Dice Input in MCP Inspector](images/demo_inspector_roll_dice_input.png)

**6. Inspecting `Roll Dice` Structured Output (`[5]`):**

![Roll Dice Tool Result in MCP Inspector](images/demo_inspector_roll_dice_result.png)

**7. Monitoring Client-to-Server JSON-RPC Messages (`Protocol` Tab):**

![MCP Inspector Protocol JSON-RPC Messages](images/demo_inspector_protocol_messages.png)

**8. Viewing Live Server Startup & Reload Logs (`Console` Tab):**

![MCP Inspector Server Console Logs](images/demo_inspector_server_console.png)

## Connecting to Claude Desktop

To integrate your custom MCP server with Claude Desktop, follow these steps:

- **Installation Command**: In your project terminal, run the command `uv run fastmcp install claude-desktop demo.py` (or `main.py` for the Expense Tracker). This registers your server with the client application:

  ```bash
  uv run fastmcp install claude-desktop demo.py
  ```

- **Windows Microsoft Store Workaround (`Claude Desktop config directory not found`)**: If you installed Claude Desktop from the Microsoft Store on Windows, its config lives under `%LOCALAPPDATA%\Claude-Data\...\claude_desktop_config.json` rather than `%APPDATA%\Claude\`, so `fastmcp install claude-desktop` will not detect it. Instead, generate the JSON snippet manually:

  ```bash
  uv run fastmcp install mcp-json demo.py
  ```

  Then open **Settings → Desktop app → Local MCP servers → Edit config** in Claude Desktop and paste the generated entry inside `"mcpServers"` (using your full `uv` path from `(Get-Command uv).Source`, and optionally `--project` to point directly at your `.venv`):

  ```json
  {
    "mcpServers": {
      "Demo Server": {
        "command": "C:/Users/<username>/.local/bin/uv.exe",
        "args": [
          "run",
          "--with",
          "fastmcp",
          "fastmcp",
          "run",
          "<path-to-project>/demo.py"
        ]
      }
    }
  }
  ```

- **Troubleshooting Configuration**: If Claude Desktop fails to connect to the server, you need to manually update the configuration file:
  - Go to your Claude Desktop settings, navigate to the `claude_desktop_config.json` file, and edit it.
  - Find your server entry and locate the `command` field. Replace the generic `uv` command with the absolute path to your `uv` executable (obtainable by running `which uv` on macOS/Linux or `(Get-Command uv).Source` in Windows PowerShell).
- **Restart**: Save the file and completely quit + restart Claude Desktop (close from the system tray so it doesn't stay minimized). Once restarted, you will see your server icon appear, allowing you to use your defined tools directly within the chat interface.

**1. Generate MCP JSON Config (`uv run fastmcp install mcp-json demo.py`):**

![fastmcp install mcp-json Output for Demo Server](images/demo_mcp_json_output.png)

**2. Open `Edit config` in Claude Desktop Settings (`Desktop app → Local MCP servers`):**

![Claude Desktop Settings Edit Config](images/claude_desktop_settings_edit_config.png)

**3. Enable `Demo Server` Under Claude Desktop Connectors:**

![Demo Server Enabled in Claude Desktop Connectors](images/claude_desktop_demo_connector.png)

**4. Approve the `Roll Dice` Tool Call in Claude Desktop:**

![Claude Desktop Roll Dice Tool Approval Prompt](images/claude_demo_roll_dice_approval.png)

**5. Roll One Die Using `Demo Server` in Chat:**

![Rolling One Die in Claude Desktop](images/claude_demo_roll_one_dice_result.png)

**6. Roll Multiple Dice with Natural Language (`roll two dice`):**

![Rolling Two Dice in Claude Desktop](images/claude_demo_roll_two_dice_result.png)

**7. Add Two Numbers Using `Demo Server` (`add 123 and 789`):**

![Adding Numbers in Claude Desktop](images/claude_demo_add_numbers_result.png)

**8. Inspect Underlying Tool `Request` and `Response` Payloads in Chat:**

![Demo Server Tool Request and Response Details](images/claude_demo_tool_request_response.png)

## Implementing Expense Tracker Tools

To implement the core features for your Expense Tracker in [main.py](main.py) (`mcp = FastMCP("ExpenseTracker")`), use the `sqlite3` library to execute SQL queries within your FastMCP tools. Follow these steps for each feature:

1. **Implement `add_expense`**
   - Define a function that accepts `date`, `amount`, `category`, `subcategory`, and `note` as arguments. Use the `@mcp.tool()` decorator to register it. Inside the function, use `sqlite3.connect(DB_PATH)` to open the database, execute a parameterized `INSERT` statement to save the transaction data, and return `{"status": "ok", "id": cur.lastrowid}`:

   ```python
   @mcp.tool()
   def add_expense(date, amount, category, subcategory="", note=""):
       '''Add a new expense entry to the database.'''
       with sqlite3.connect(DB_PATH) as c:
           cur = c.execute(
               "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
               (date, amount, category, subcategory, note)
           )
           return {"status": "ok", "id": cur.lastrowid}
   ```

2. **Implement `list_expenses`**
   - Create a function that retrieves records from the database. To make it dynamic, update the function to accept `start_date` and `end_date` parameters. Within the function, use a `SELECT` statement with a `WHERE date BETWEEN ? AND ?` clause to filter entries within the specified inclusive range, map column names from `cur.description`, and return the list of dictionaries to the client:

   ```python
   @mcp.tool()
   def list_expenses(start_date, end_date):
       '''List expense entries within an inclusive date range.'''
       with sqlite3.connect(DB_PATH) as c:
           cur = c.execute(
               """
               SELECT id, date, amount, category, subcategory, note
               FROM expenses
               WHERE date BETWEEN ? AND ?
               ORDER BY id ASC
               """,
               (start_date, end_date)
           )
           cols = [d[0] for d in cur.description]
           return [dict(zip(cols, r)) for r in cur.fetchall()]
   ```

3. **Implement `summarize`**
   - Develop the `summarize` tool (which takes `start_date`, `end_date`, and an optional `category` argument). Use a base SQL query with `SUM(amount)` and `GROUP BY category`. If a category is provided, append `AND category = ?` to filter the sum accordingly before returning the summarized totals:

   ```python
   @mcp.tool()
   def summarize(start_date, end_date, category=None):
       '''Summarize expenses by category within an inclusive date range.'''
       with sqlite3.connect(DB_PATH) as c:
           query = (
               """
               SELECT category, SUM(amount) AS total_amount
               FROM expenses
               WHERE date BETWEEN ? AND ?
               """
           )
           params = [start_date, end_date]

           if category:
               query += " AND category = ?"
               params.append(category)

           query += " GROUP BY category ORDER BY category ASC"

           cur = c.execute(query, params)
           cols = [d[0] for d in cur.description]
           return [dict(zip(cols, r)) for r in cur.fetchall()]
   ```

   - Finally, start the server entrypoint at the bottom of [main.py](main.py):

   ```python
   if __name__ == "__main__":
       mcp.run()
   ```

**1. Generate `ExpenseTracker` MCP JSON Config (`uv run fastmcp install mcp-json main.py`):**

![fastmcp install mcp-json Output for ExpenseTracker](images/expense_tracker_mcp_json_output.png)

**2. Enable `ExpenseTracker` Alongside `Demo Server` in Claude Desktop Connectors:**

![ExpenseTracker Enabled in Claude Desktop Connectors](images/claude_desktop_expense_tracker_connector.png)

**3. Approve `Add Expense` Execution in Claude Desktop:**

![Claude Desktop Add Expense Tool Approval Prompt](images/claude_expense_add_approval.png)

**4. Adding a Travel Expense via Natural Language (`add_expense`):**

![Adding Cab Expense in Claude Desktop](images/claude_expense_add_cab_result.png)

**5. Adding a Groceries Expense with Inferred Date (`add_expense`):**

![Adding Groceries Expense in Claude Desktop](images/claude_expense_add_groceries_result.png)

**6. Retrieving Filtered Expenses in a Markdown Table (`list_expenses`):**

![Listing December 2026 Expenses in Claude Desktop](images/claude_expense_list_december_result.png)

## Adding SQLite Database Storage

To enable persistent storage for the expense tracker, [main.py](main.py) integrates an SQLite database directly into the project folder (`DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")`). This setup allows the MCP server to save and manage transaction data instead of relying on temporary memory.

**The implementation follows these core principles:**

- **Database Selection**: SQLite (`expenses.db`) is chosen for its simplicity, as it requires no complex configuration and stores the database file locally within the project directory.
- **Schema Fields**: The `expenses` table schema stores `id` (`PRIMARY KEY AUTOINCREMENT`), `date`, `amount`, `category`, `subcategory`, and `note`.
- **Initialization (`init_db`)**: On startup, `main.py` calls `init_db()` using Python's built-in `sqlite3` library to create the `expenses` table if it does not already exist:

```python
from fastmcp import FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP("ExpenseTracker")

def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)

init_db()
```

**Inspecting Persisted Records in `expenses.db` (`id`, `date`, `amount`, `category`, `subcategory`, `note`):**

![SQLite Expenses Table Rows](images/expenses_db_sqlite_rows.png)

## Category Management with JSON Resources

To keep expense categorization consistent across prompts, [main.py](main.py) exposes [categories.json](categories.json) as an MCP **Resource**:

- **Problem**: Users may type inconsistent category names for similar expenses (for example, `"Transport"` vs `"Travel"`).
- **Solution**: Expose the allowed categories and subcategories from `CATEGORIES_PATH` (`categories.json`) at the resource URI `expense://categories` with `mime_type="application/json"` using `@mcp.resource(...)`. Reading the file on each request also lets you update `categories.json` without restarting the MCP server:

```python
@mcp.resource("expense://categories", mime_type="application/json")
def categories():
    # Read fresh each time so you can edit the file without restarting
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return f.read()
```

## FastMCP & FastAPI Compatibility

The compatibility between FastMCP and FastAPI is a significant advantage for developers, as the two frameworks share a similar design philosophy. Their architecture is conceptually aligned, allowing for seamless integration between them.

**Core Compatibility Features:**

- **Interoperability**: FastMCP is built to be compatible with FastAPI. This means you can convert an existing FastAPI application into a FastMCP server with minimal code, or conversely, create a FastAPI app from a FastMCP server.
- **Easy Conversion**: Developers can leverage the `FastMCP.from_fastapi()` function to bridge these technologies, allowing them to expose business logic through both standard API endpoints and MCP-enabled interfaces.

**Benefits for Business-Grade Applications:**

- **Reduced Development Time**: Businesses that already have an established backend (e.g., an existing FastAPI expense tracker) do not need to rebuild their logic from scratch to support AI integration. They can simply wrap their current application to enable natural language interaction via Claude Desktop.
- **Multi-Platform Deployment**: By using this compatibility, a company can maintain one set of core logic that simultaneously powers:
  - Traditional frontends (Web, Android, and iPhone apps) via FastAPI endpoints.
  - AI-powered chat interfaces (like Claude Desktop or ChatGPT) via FastMCP tools.
- **Standardization**: This approach allows businesses to adopt MCP technology without sacrificing their existing investment in FastAPI architecture, providing a clear path to modernize applications for the era of LLMs.

**FastMCP & FastAPI Interoperability and Multi-Platform Benefits:**

![FastMCP and FastAPI Compatibility](images/fastmcp_fastapi_compatibility.png)

## Converting a FastAPI App to an MCP Server

This tutorial demonstrates a highly efficient method for businesses to leverage their existing FastAPI backend for AI integration by converting it into a FastMCP server.

**Steps to Convert FastAPI to MCP:**

- **Install FastAPI & Uvicorn**: Add FastAPI and Uvicorn to your project environment:
  ```bash
  uv add fastapi uvicorn
  ```
- **Define the FastAPI App (`app = FastAPI(...)`) and Convert with `from_fastapi`**:
  - In [server.py](server.py), `ExpenseCreate` (a Pydantic `BaseModel`) validates incoming JSON payloads (`date`, `amount`, `category`, `subcategory`, `note`), while `init_db()` ensures the shared `expenses.db` table exists.
  - Each FastAPI route sets an explicit `operation_id` (`add_expense`, `list_expenses`, `summarize_expenses`, `get_categories`) so `FastMCP.from_fastapi()` generates clean, predictable MCP tool names alongside the REST endpoints and Swagger UI (`/docs`).
  - **Code in [server.py](server.py):**

```python
import json
import os
import sqlite3
from typing import Optional

from fastapi import FastAPI, Query
from fastmcp import FastMCP
from pydantic import BaseModel

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

app = FastAPI(
    title="Expense Tracker API",
    description="REST API for tracking expenses, exposing Swagger UI (/docs) and FastMCP tools.",
    version="0.1.0",
)


class ExpenseCreate(BaseModel):
    """Request payload for creating an expense entry."""

    date: str
    amount: float
    category: str
    subcategory: str = ""
    note: str = ""


def init_db() -> None:
    """Initialize the SQLite expenses table if it does not exist."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
            """
        )


init_db()


@app.post("/expenses", operation_id="add_expense")
def add_expense(expense: ExpenseCreate) -> dict:
    """Add a new expense entry to the database."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (expense.date, expense.amount, expense.category, expense.subcategory, expense.note),
        )
        return {"status": "ok", "id": cur.lastrowid}


@app.get("/expenses", operation_id="list_expenses")
def list_expenses(
    start_date: str = Query(..., description="Inclusive start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Inclusive end date (YYYY-MM-DD)"),
) -> list[dict]:
    """List expense entries within an inclusive date range."""
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            SELECT id, date, amount, category, subcategory, note
            FROM expenses
            WHERE date BETWEEN ? AND ?
            ORDER BY id ASC
            """,
            (start_date, end_date),
        )
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@app.get("/expenses/summary", operation_id="summarize_expenses")
def summarize(
    start_date: str = Query(..., description="Inclusive start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="Inclusive end date (YYYY-MM-DD)"),
    category: Optional[str] = Query(None, description="Optional category filter"),
) -> list[dict]:
    """Summarize expenses by category within an inclusive date range."""
    with sqlite3.connect(DB_PATH) as conn:
        query = """
            SELECT category, SUM(amount) AS total_amount
            FROM expenses
            WHERE date BETWEEN ? AND ?
        """
        params: list = [start_date, end_date]

        if category:
            query += " AND category = ?"
            params.append(category)

        query += " GROUP BY category ORDER BY category ASC"

        cur = conn.execute(query, params)
        cols = [d[0] for d in cur.description]
        return [dict(zip(cols, r)) for r in cur.fetchall()]


@app.get("/categories", operation_id="get_categories")
def categories() -> dict:
    """Return valid expense categories and subcategories."""
    with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


mcp = FastMCP.from_fastapi(
    app=app,
    name="ExpenseTrackerMCP",
)

if __name__ == "__main__":
    mcp.run()
```

- **Run Swagger UI (`/docs`), Inspect, and Run the MCP Server**:
  - **Open Swagger UI (`/docs`)** via Uvicorn (then visit `http://127.0.0.1:8000/docs` in your browser; note that pure `FastMCP` servers only expose `/mcp`, whereas `FastAPI` provides `/docs`):
    ```bash
    uv run uvicorn server:app --reload --port 8000
    ```
  - **Inspect the converted MCP tools** with MCP Inspector to verify that the FastAPI endpoints are exposed as MCP tools (`list_expenses`, `add_expense`, `summarize_expenses`, `get_categories`):
    ```bash
    uv run fastmcp dev inspector server.py
    ```
  - **Run `server.py` directly** as an MCP server:
    ```bash
    uv run fastmcp run server.py
    ```

**1. Explore Expense Tracker Endpoints in FastAPI Swagger UI (`/docs`):**

![Expense Tracker FastAPI Swagger UI Docs](images/fastapi_swagger_ui_docs.png)

**2. Inspect Auto-Converted `ExpenseTrackerMCP` Tools in MCP Inspector:**

![ExpenseTrackerMCP Tools in MCP Inspector](images/fastapi_mcp_inspector_tools.png)

**3. Test Converted `Add Expense` Tool (`amount = 2000`, `Shopping / Sports`):**

![Testing Converted add_expense Tool in MCP Inspector](images/fastapi_mcp_inspector_add_expense_input.png)

**4. Verify `add_expense` Response (`id: 3`) and JSON-RPC Protocol Messages:**

![Converted add_expense Result and Protocol Messages](images/fastapi_mcp_inspector_add_expense_protocol.png)

**5. Review Live Server Console Logs for `ExpenseTrackerMCP`:**

![Converted add_expense Result and Server Console](images/fastapi_mcp_inspector_add_expense_console.png)

**6. Confirm Row `id: 3` Saved in `expenses.db`:**

![Updated SQLite Table After FastAPI MCP Tool Call](images/fastapi_mcp_sqlite_updated_rows.png)

**Strategic Advantages for Multi-Platform Deployment:**

- **Single Source of Truth**: By maintaining one core FastAPI application, companies can serve both traditional frontends (Web, Android, iOS) and LLM-powered interfaces (Claude Desktop, ChatGPT) simultaneously.
- **Reduced Overhead**: This approach eliminates the need to rewrite business logic or maintain two separate codebases for API and MCP functionality, drastically reducing development and maintenance time.
- **Easy Adoption**: It allows organizations to modernize their existing infrastructure for the era of AI without needing to perform a full system migration.

## Roadmap: Moving to a Remote Server

This tutorial summarizes the progress made in building a functional, local-only Expense Tracker MCP server. While the current implementation operates on your local machine via `stdio` transport, the final goal is to make this tool accessible globally.

**Next Steps: Moving to Production**

- **Production-Ready Deployment**: The next stage in the roadmap involves converting this local server into a remote server.
- **Hosting**: This will include deploying the server to a cloud hosting provider, allowing users from anywhere in the world to connect their Claude Desktop or other MCP-compatible clients to the expense tracker remotely.
- **Feature Enhancements**: Continue building upon the current code by adding features like delete/edit functionality, credit tracking, and budget management before moving to a remote environment.

## Key Takeaways

- **FastMCP Simplifies MCP Development**: Built on top of the official low-level MCP SDK (like Flask over WSGI), **FastMCP** lets you turn regular Python functions into MCP tools using simple `@mcp.tool` decorators with minimal boilerplate.
- **Rapid Local Workflow (`uv` + MCP Inspector)**: Initialize projects with `uv init .` and `uv add fastmcp`, debug and inspect JSON-RPC tool calls locally via `uv run fastmcp dev inspector main.py`, and install into Claude Desktop using `uv run fastmcp install claude-desktop main.py`.
- **Persistent Natural Language Workflows**: Combining FastMCP tools (`add_expense`, `list_expenses`, `summarize`) with `sqlite3` lets users record, query, and analyze expenses via natural language without manual forms.
- **FastAPI to MCP Reuse**: Existing backends can be wrapped with `FastMCP.from_fastapi(app=app, ...)` so one codebase powers both traditional apps (Web/mobile) and AI clients simultaneously.
- **Path to Production**: Local `stdio` servers are ideal for development and personal workflows, laying the groundwork for deploying remote, cloud-hosted MCP servers.

## Conclusion

Building a local MCP server with **FastMCP**, **SQLite**, and the **MCP Inspector** turns theoretical protocol concepts into a practical, natural-language application inside Claude Desktop. From creating simple tools and debugging JSON-RPC messages to persisting structured expense records and wrapping existing **FastAPI** backends with `FastMCP.from_fastapi()`, you now have a complete local development workflow—ready to be extended with richer features and deployed as a remote, production-ready MCP server.
