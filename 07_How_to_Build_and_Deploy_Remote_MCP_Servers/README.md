# How to Build & Deploy Remote MCP Servers

## Overview

In this tutorial, we continue our MCP (Model Context Protocol) series and move from local MCP servers to remote MCP servers using the **FastMCP** library.

You’ll first learn the difference between local and remote servers, why remote servers matter for enterprise workloads, and their trade-offs. Then, following the step-by-step workflow, we’ll build a simple remote MCP server, test it with the MCP Inspector, deploy it on **FastMCP Cloud**, connect it to **Claude Desktop**, convert our **Expense Tracker** server into an async remote MCP server, and identify architectural flaws such as blocking DB calls, Free-plan connector limits (bridged with a local proxy), ephemeral storage, and multi-user authentication.

What you’ll learn in this tutorial:

- The difference between local and remote MCP servers
- Building a basic remote MCP server (`add`, `random_number`, and `info://server` in [test.py](test.py))
- Running and debugging your remote HTTP server with MCP Inspector (`streamable http`)
- Pushing to GitHub and deploying globally on FastMCP Cloud (`horizon.prefect.io`)
- Connecting your deployed remote server to Claude Desktop via **Custom Connector**
- Converting and deploying the **Expense Tracker** MCP server ([main.py](main.py) + [categories.json](categories.json)), fixing read-only DB errors with `tempfile.gettempdir()`
- Upgrading synchronous `sqlite3` to non-blocking `async`/`await` with `aiosqlite`
- Bridging additional remote MCP servers beyond the Free-plan custom connector limit using a local proxy ([proxy.py](proxy.py) via `FastMCP.as_proxy`)

## Local vs. Remote MCP Servers

In the previous tutorial of this series, we covered how to build local MCP (Model Context Protocol) servers using the FastMCP library. This tutorial shifts the focus from local servers to remote MCP servers:

- **Local MCP Server**:
  - Runs on the same machine as the MCP host and client.
  - **Advantage**: Faster, because all communication stays on the same machine.
- **Remote MCP Server**:
  - Runs on a different machine (usually accessible over the internet).
  - **Advantages**:
    - **Scalability**: Supports multiple clients simultaneously.
    - **Performance**: Can be hosted on more powerful cloud machines, making it suitable for compute-intensive tasks.
    - **Enterprise Suitability**: Most enterprise MCP servers run remotely so teams and organizations can share capabilities.
  - **Disadvantage**:
    - **Network Latency**: Relatively slower than local servers because requests travel over the internet/network.

**Local vs. Remote MCP Servers Comparison:**

![Local vs. Remote MCP Servers](images/local_vs_remote_mcp_servers.png)

## Plan of Action: Remote MCP Servers

This tutorial follows a four-step plan to guide the transition from local to remote MCP servers:

1. **Build a Simple Remote MCP Server**: Create a basic server with simple functionality (`add` and `random_number`), deploy it, and test it in Claude Desktop.
2. **Integrate Expense Tracker**: Adapt the existing Expense Tracker MCP server code into the remote server setup and add `categories.json`.
3. **Deploy to FastMCP Cloud**: Push to GitHub and use FastMCP Cloud (`fastmcp.cloud` / `horizon.prefect.io`) to host and auto-deploy the remote server globally.
4. **Identify & Rectify Issues**: Fix cloud read-only database issues, replace blocking `sqlite3` calls with async `aiosqlite`, build a local proxy to bypass Free-plan custom connector limits, and examine multi-user authentication requirements.

**Four-Step Plan of Action for Remote MCP Servers:**

![Plan of Action Remote MCP Servers](images/plan_of_action_remote_mcp_servers.png)

## Building a Simple Remote MCP Server

From a code perspective, a remote MCP server looks almost identical to a local MCP server—the main change is switching from local `stdio` transport to `http` transport. Follow these steps:

1. **Install Dependencies & Set Up Project**:
   - Install `uv`:

     ```bash
     pip install uv
     ```

   - Create a new folder (e.g., `test-remote-mcp-server`), open it in VS Code, and initialize it with `uv`:

     ```bash
     uv init .
     ```

   - Add `fastmcp` (or `mcp`) and verify the installation:

     ```bash
     uv add fastmcp
     uv run fastmcp version
     ```

   **1. Initialize Project (`uv init .`) and Install FastMCP (`uv add fastmcp`):**

   ![uv init and uv add fastmcp](images/uv_init_and_add_fastmcp.png)

   ![FastMCP Version Output](images/fastmcp_version.png)

2. **Write the Simple Remote Server Code ([test.py](test.py) / `main.py`)**:
   - Define two tools (`add` and `random_number`) and a resource (`info://server`).
   - **Key Difference from a Local Server**:
     - **Local Server**: Uses `mcp.run()` (defaults to `stdio` transport).
     - **Remote Server**: Uses `http` (Streamable HTTP) transport bound to `0.0.0.0` and a port (e.g., `8000`):

   ```python
   from fastmcp import FastMCP
   import random
   import json

   # Create the FastMCP server instance
   mcp = FastMCP("Simple Calculator Server")

   # Tool: Add two numbers
   @mcp.tool
   def add(a: int, b: int) -> int:
       """Add two numbers together."""
       return a + b

   # Tool: Generate a random number
   @mcp.tool
   def random_number(min_val: int = 1, max_val: int = 100) -> int:
       """Generate a random number within a range."""
       return random.randint(min_val, max_val)

   # Resource: Server information
   @mcp.resource("info://server")
   def server_info() -> str:
       """Get information about this server."""
       info = {
           "name": "Simple Calculator Server",
           "version": "1.0.0",
           "description": "A basic MCP server with math tools",
           "tools": ["add", "random_number"],
           "author": "Your Name"
       }
       return json.dumps(info, indent=2)

   # Start the server
   if __name__ == "__main__":
       mcp.run(transport="http", host="0.0.0.0", port=8000)
   ```

3. **Run the Server Directly**:
   - Run the script directly with `uv run test.py` (or `uv run main.py` in a standalone project), or launch via the FastMCP CLI:

     ```bash
     uv run fastmcp run test.py --transport http --host 0.0.0.0 --port 8000
     ```

   **2. Running `Simple Calculator Server` over HTTP (`http://0.0.0.0:8000/mcp`):**

   ![Running Simple Remote Server over HTTP](images/simple_server_http_running.png)

4. **Run and Debug with MCP Inspector**:
   - Launch the MCP Inspector against your server:

     ```bash
     uv run fastmcp dev inspector test.py
     ```

   - In the browser Inspector, select **`Streamable HTTP`** (or **`STDIO`** when testing locally via the Inspector CLI), click **Connect**, inspect resources (`info://server`) and tools (`add`, `random_number`), and run test calls:

   **3. `Simple Calculator Server` Connected in MCP Inspector:**

   ![Simple Calculator Server Connected in MCP Inspector](images/simple_inspector_connected.png)

   **4. Listing Registered Tools (`add` and `random_number`) in MCP Inspector:**

   ![Simple Calculator Server Tools List](images/simple_inspector_tools_list.png)

   **5. Testing the `Add` Tool (`a = 3`, `b = 6`):**

   ![Testing Add Tool Input in MCP Inspector](images/simple_inspector_add_input.png)

   **6. Verifying `Add` Structured Output (`result: 9`):**

   ![Add Tool Result in MCP Inspector](images/simple_inspector_add_result.png)

   **7. Testing `Random Number` with Range (`min_val = 10`, `max_val = 100`):**

   ![Testing Random Number Input in MCP Inspector](images/simple_inspector_random_input.png)

   **8. Verifying `Random Number` Output (`result: 63`):**

   ![Random Number Tool Result in MCP Inspector](images/simple_inspector_random_result.png)

## Creating a GitHub Repository & Deploying to FastMCP Cloud

Once the simple remote server works locally, push it to GitHub and deploy it on **FastMCP Cloud** (`fastmcp.cloud` / `horizon.prefect.io`) so anyone can access it via a public URL:

1. **Create a GitHub Repository & Push Code**:
   - Go to GitHub and create a new public repository (e.g., `test-remote-mcp-server`).
   - Initialize Git, commit your files, add the remote origin, and push to `main`:

     ```bash
     git init
     git add .
     git commit -m "initial commit"
     git remote add origin <url>
     git push origin main
     ```

2. **Deploy on FastMCP Cloud (`fastmcp.cloud` / `horizon.prefect.io`)**:
   - Open `fastmcp.cloud` (FastMCP Gateway), sign in, and connect your GitHub account.
   - Select your repository, set the entrypoint to `main.py`, configure the server name/URL, and click **Deploy Server**.

   **1. Open FastMCP Gateway (`horizon.prefect.io`):**

   ![FastMCP Gateway Landing Page](images/fastmcp_gateway_landing.png)

   **2. View the FastMCP Gateway Dashboard (`Home`):**

   ![FastMCP Gateway Home Dashboard](images/fastmcp_gateway_home.png)

   **3. Click `Deploy your FastMCP server` in FastMCP Gateway:**

   ![Add First MCP Server in FastMCP Gateway](images/fastmcp_gateway_add_server.png)

   **4. Click `Connect GitHub` to Link Your Repository:**

   ![Connect GitHub in FastMCP Gateway](images/fastmcp_gateway_connect_github.png)

   **5. Authorize the Prefect FastMCP Gateway GitHub App:**

   ![Authorize Prefect FastMCP Gateway on GitHub](images/github_oauth_authorize_gateway.png)

   **6. Select Repositories to Grant FastMCP Gateway Access:**

   ![Select Repository During GitHub App Install](images/github_install_select_repo.png)

   **7. Confirm GitHub Account Connection in FastMCP Gateway:**

   ![GitHub Connected Confirmation](images/fastmcp_gateway_github_connected.png)

   **8. Select Your Pushed GitHub Repository in FastMCP Cloud:**

   ![Select Repository to Deploy in FastMCP Cloud](images/fastmcp_cloud_select_repository.png)

   **9. Configure Server Name, Entrypoint (`main.py`), and Endpoint URL:**

   ![Configure and Deploy Server in FastMCP Cloud](images/fastmcp_cloud_deploy_config.png)

   **10. Initiate Server Deployment (`Deploying server...`):**

   ![Deploying Server Progress](images/fastmcp_cloud_deploying_server.png)

   **11. Monitor Initial Build Progress (`Building`):**

   ![Initial Deployment Building Status](images/fastmcp_cloud_deployment_building.png)

   **12. Confirm Live Production Deployment of `Simple Calculator Server` (`01a0a90`):**

   ![Live Deployment of Simple Calculator Server](images/fastmcp_cloud_simple_live.png)

## Connecting the Remote Server to Claude Desktop (Custom Connector)

Once your simple remote server is deployed on FastMCP Cloud, copy its public `/mcp` URL (`https://<your-server>.fastmcp.app/mcp`) and connect it to **Claude Desktop**.

- **Direct Custom Connector**:
  - Open **Plugins → Add → Add custom connector** (or **Settings → Connectors → Add Custom Connector**) in Claude Desktop.
  - Paste your FastMCP Cloud `/mcp` URL, complete OAuth authorization if prompted, and start calling your remote tools in chat.
  - _(Note: **Add custom connector** is now available on the Claude **Free plan** as well, limited to **1 custom connector** at a time—paid plans allow more. If you hit that 1-connector limit or want to connect multiple remote servers via local config, see the **Manual Local Proxy Workaround** using [proxy.py](proxy.py) in the flaws section below.)_

  **1. Open Chat `+ → Plugins → Add or manage plugins`:**

  ![Open Plugins Menu in Claude Desktop](images/claude_open_plugins_menu.png)

  **2. Click `Add → Add custom connector` in Plugins:**

  ![Add Custom Connector in Claude Plugins](images/claude_plugins_add_custom_connector.png)

  **3. Enter the Deployed FastMCP Cloud Server URL (`.../mcp`):**

  ![Enter Remote Server URL in Claude Desktop](images/claude_custom_connector_url.png)

  **4. Verify Auto-Detected OAuth Settings and Click `Add`:**

  ![Custom Connector OAuth Settings](images/claude_custom_connector_oauth_settings.png)

  **5. Complete FastMCP Gateway Authorization Redirect:**

  ![FastMCP Gateway Authorization Complete](images/fastmcp_gateway_authorization_complete.png)

  **6. Grant Claude Access to Your Account (`Allow access`):**

  ![Claude OAuth Allow Access](images/claude_oauth_allow_access.png)

  **7. Confirm Connector Sign-In Details (`One last check`):**

  ![Claude OAuth One Last Check](images/claude_oauth_one_last_check.png)

  **8. Confirm Remote `Simple Calculator Server` Tools (`add`, `random_number`) Are Connected:**

  ![Remote Simple Calculator Connector Connected](images/claude_custom_connector_simple_tools.png)

  **9. Verify Remote Connector Appears Under Active Plugins:**

  ![Remote Connector in Active Plugins List](images/claude_plugins_active_list.png)

  **10. Test Remote `Random Number` Tool in Claude Desktop Chat:**

  ![Testing Remote Random Number Tool in Claude](images/claude_remote_random_result.png)

## Converting the Expense Tracker to a Remote Server

Now that the deployment pipeline works, we upgrade the same remote project from the Simple Calculator to our **Expense Tracker** server ([main.py](main.py)):

**Converting Expense Tracker to a Remote MCP Server Workflow:**

![Converting Expense Tracker to Remote Server](images/converting_expense_tracker_to_remote_server.png)

1. **Integrate Code & Categories**:
   - Replace `main.py` with the Expense Tracker MCP server code ([main.py](main.py)) and add [categories.json](categories.json) to the project directory.
   - Use `mcp.run(transport="http", host="0.0.0.0", port=8000)` at the entrypoint.
   - **Fixing the Cloud Read-Only Database Error (`init_db`)**: When deployed remotely, writing `expenses.db` inside the read-only application directory raises a `readonly` SQLite error. To fix this, store `expenses.db` in the OS temp directory (`tempfile.gettempdir()`), run synchronous `sqlite3` once at startup in `init_db()` with `PRAGMA journal_mode=WAL`, and run a write-access check (`INSERT` + `DELETE` test row) to verify permissions immediately on boot:

     ```python
     from fastmcp import FastMCP
     import os
     import aiosqlite
     import tempfile

     TEMP_DIR = tempfile.gettempdir()
     DB_PATH = os.path.join(TEMP_DIR, "expenses.db")
     CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

     print(f"Database path: {DB_PATH}")

     mcp = FastMCP("ExpenseTracker")

     def init_db():  # Keep as sync for initialization
         try:
             import sqlite3
             with sqlite3.connect(DB_PATH) as c:
                 c.execute("PRAGMA journal_mode=WAL")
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
                 # Test write access
                 c.execute("INSERT OR IGNORE INTO expenses(date, amount, category) VALUES ('2000-01-01', 0, 'test')")
                 c.execute("DELETE FROM expenses WHERE category = 'test'")
                 print("Database initialized successfully with write access")
         except Exception as e:
             print(f"Database initialization error: {e}")
             raise

     # Initialize database synchronously at module load
     init_db()
     ```

   - **Categories Resource with Fallback (`expense:///categories`)**: Notice the resource URI uses three slashes (`expense:///categories` instead of `expense://categories`), and falls back to an embedded `default_categories` dictionary if `categories.json` is not found on disk:

     ```python
     @mcp.resource("expense:///categories", mime_type="application/json")
     def categories():
         try:
             default_categories = {
                 "categories": [
                     "Food & Dining", "Transportation", "Shopping",
                     "Entertainment", "Bills & Utilities", "Healthcare",
                     "Travel", "Education", "Business", "Other"
                 ]
             }
             try:
                 with open(CATEGORIES_PATH, "r", encoding="utf-8") as f:
                     return f.read()
             except FileNotFoundError:
                 import json
                 return json.dumps(default_categories, indent=2)
         except Exception as e:
             return f'{{"error": "Could not load categories: {str(e)}"}}'
     ```

2. **Test Locally Before Pushing**:
   - Run `uv run main.py` to initialize the database and `uv run fastmcp dev inspector main.py` to verify `add_expense`, `list_expenses`, `summarize`, and `expense:///categories` in MCP Inspector:

   **1. Run `ExpenseTracker` Locally (`uv run main.py`):**

   ![Running ExpenseTracker Locally](images/expense_tracker_local_run.png)

   **2. Verify `add_expense`, `list_expenses`, and `summarize` in MCP Inspector:**

   ![ExpenseTracker Tools in MCP Inspector](images/expense_tracker_inspector_tools.png)

3. **Push to GitHub for Auto-Deploy on FastMCP Cloud**:
   - Commit and push your changes (`git add .`, `git commit -m "..."`, `git push origin main`). FastMCP Cloud automatically detects the new commit and builds a new production deployment:

   **3. Monitor Updated Expense Tracker Build on FastMCP Cloud:**

   ![ExpenseTracker Deployment Building in FastMCP Gateway](images/fastmcp_cloud_expense_tracker_building.png)

   **4. Confirm `ExpenseTracker` Deployment Is Live (`15d31ca`):**

   ![ExpenseTracker Live Deployment in FastMCP Gateway](images/fastmcp_cloud_expense_tracker_live.png)

   **5. Confirm Final Production Deployment (`5b3c808`) on FastMCP Gateway:**

   ![Live Production Deployment in FastMCP Gateway](images/fastmcp_cloud_deployment_live.png)

4. **Test the Remote Expense Tracker in Claude Desktop**:
   - Restart Claude Desktop (or toggle the connector) so the updated `ExpenseTracker` tools load, then test adding and listing expenses via natural language:

   **6. Enable the Remote MCP Connector in the Chat Menu:**

   ![Enable Remote MCP Connector in Claude Chat](images/claude_connectors_remote_enabled.png)

   **7. Verify Remote `ExpenseTracker` Tools (`add_expense`, `list_expenses`, `summarize`) Are Connected:**

   ![Remote ExpenseTracker Connector Tools Connected](images/claude_remote_expense_connector_tools.png)

   **8. Approve `Add Expense` Execution on the Remote Server:**

   ![Approve Remote Add Expense Tool in Claude](images/claude_remote_add_expense_approval.png)

   **9. Add an Expense via the Remote FastMCP Cloud Server (`add_expense`):**

   ![Adding Expense via Remote MCP Server in Claude](images/claude_remote_add_expense_result.png)

   **10. Retrieve Expenses from the Remote Server in a Markdown Table (`list_expenses`):**

   ![Listing Expenses from Remote MCP Server in Claude](images/claude_remote_list_expenses_result.png)

## Identifying & Fixing Flaws (Concurrency, Proxy Access & Auth)

With the remote Expense Tracker working, we identify and address key architectural and access flaws in the initial setup:

### 1. Eliminating Synchronous / Blocking Operations (`sqlite3` → `aiosqlite`)

- **The Issue**: The initial server operated synchronously—if one user called `add_expense`, SQLite calls blocked the event loop so other concurrent clients had to wait in a queue.
- **The Solution**: Add `aiosqlite` (`uv add aiosqlite`) and convert all database-backed tools (`add_expense`, `list_expenses`, `summarize`) in [main.py](main.py) to `async def` using `async with aiosqlite.connect(DB_PATH)`, `await c.execute(...)`, `await cur.fetchall()`, and `await c.commit()`, wrapped in structured `try/except` error handling (including detecting `"readonly"` database errors, sorting expenses newest-first in `list_expenses`, and returning category `count` + `total_amount` sorted descending in `summarize`):

  ```python
  @mcp.tool()
  async def add_expense(date, amount, category, subcategory="", note=""):
      '''Add a new expense entry to the database.'''
      try:
          async with aiosqlite.connect(DB_PATH) as c:
              cur = await c.execute(
                  "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
                  (date, amount, category, subcategory, note)
              )
              expense_id = cur.lastrowid
              await c.commit()
              return {"status": "success", "id": expense_id, "message": "Expense added successfully"}
      except Exception as e:
          if "readonly" in str(e).lower():
              return {"status": "error", "message": "Database is in read-only mode. Check file permissions."}
          return {"status": "error", "message": f"Database error: {str(e)}"}

  @mcp.tool()
  async def list_expenses(start_date, end_date):
      '''List expense entries within an inclusive date range.'''
      try:
          async with aiosqlite.connect(DB_PATH) as c:
              cur = await c.execute(
                  """
                  SELECT id, date, amount, category, subcategory, note
                  FROM expenses
                  WHERE date BETWEEN ? AND ?
                  ORDER BY date DESC, id DESC
                  """,
                  (start_date, end_date)
              )
              cols = [d[0] for d in cur.description]
              return [dict(zip(cols, r)) for r in await cur.fetchall()]
      except Exception as e:
          return {"status": "error", "message": f"Error listing expenses: {str(e)}"}

  @mcp.tool()
  async def summarize(start_date, end_date, category=None):
      '''Summarize expenses by category within an inclusive date range.'''
      try:
          async with aiosqlite.connect(DB_PATH) as c:
              query = """
                  SELECT category, SUM(amount) AS total_amount, COUNT(*) as count
                  FROM expenses
                  WHERE date BETWEEN ? AND ?
              """
              params = [start_date, end_date]

              if category:
                  query += " AND category = ?"
                  params.append(category)

              query += " GROUP BY category ORDER BY total_amount DESC"

              cur = await c.execute(query, params)
              cols = [d[0] for d in cur.description]
              return [dict(zip(cols, r)) for r in await cur.fetchall()]
      except Exception as e:
          return {"status": "error", "message": f"Error summarizing expenses: {str(e)}"}

  if __name__ == "__main__":
      mcp.run(transport="http", host="0.0.0.0", port=8000)
  ```

- **Ephemeral `/tmp` Storage Limitation**: Writing SQLite to `tempfile.gettempdir()` solves read-only filesystem errors on FastMCP Cloud, but container temp storage is ephemeral across worker restarts/redeploys—meaning newly added rows can disappear or reuse earlier IDs unless backed by an external persistent database:

  **Observed Stateless Cloud Persistence Issue (ID Reused / Earlier Entry Missing Across Container State):**

  ![Remote Expense Overwrite Issue in Claude](images/claude_remote_expense_overwrite_issue.png)

### 2. Bypassing Free-Plan Connector Limits (Local Proxy via [proxy.py](proxy.py))

- **The Issue**: Originally, **Add custom connector** required a paid Claude Pro plan; today, the Claude **Free plan** allows **1 custom connector** at a time. If you need to connect more than one remote MCP server on the Free plan (or bridge a remote server over `stdio`), you still need a local workaround.
- **The Solution**: Create a lightweight local proxy ([proxy.py](proxy.py)) using `FastMCP.as_proxy(...)`. Claude Desktop talks to `proxy.py` over local `stdio`, and `proxy.py` forwards requests over Streamable HTTP to your FastMCP Cloud URL:

  ```python
  from fastmcp import FastMCP

  # Create a proxy to your remote FastMCP Cloud server
  mcp = FastMCP.as_proxy(
      "https://shubham-nagar.fastmcp.app/mcp",  # Standard FastMCP Cloud URL
      name="Shubham Server Proxy"
  )

  if __name__ == "__main__":
      # Runs via STDIO so Claude Desktop can connect locally
      mcp.run()
  ```

- **Install and Troubleshoot in Claude Desktop**:
  - Register the proxy server with Claude Desktop:

    ```bash
    uv run fastmcp install claude-desktop proxy.py
    ```

  - If the proxy fails to start on launch, open `claude_desktop_config.json` and update `"command"` from `"uv"` to the full, absolute path of your `uv` executable (`which uv` on macOS/Linux or `(Get-Command uv).Source` in Windows PowerShell).

  **Bypassing Free-Plan Connector Limits (`proxy.py` Local Proxy Workflow):**

  ![Local Proxy Guide for Claude Connectors](images/local_proxy_guide_for_claude_connectors.png)

### 3. Missing User Isolation & Authentication (Why Remote Multi-User Needs Auth)

- **The Logical Flaw**: Currently, the `expenses` SQLite table has **no `user_id` column** and **no authentication layer**. If 10 users connect to the same remote MCP server URL, every user writes to and reads from the same shared table—meaning any user can list everyone else's expenses.
- **Why Simply Adding `user_id` Isn't Enough**: Without authentication between the LLM host/client and the MCP server, you cannot trust a user-supplied ID in chat.
- **Next Steps in the Series**: Solving this cleanly requires adding **Authentication**, **custom MCP Clients** (instead of relying solely on Claude Desktop), and advanced MCP features such as **Sessions**, **Sampling**, and **Elicitation**.

## Key Takeaways

- **Remote Servers Enable Scale & Enterprise Use**: Unlike local `stdio` servers tied to one machine, remote MCP servers run over HTTP, serve multiple clients concurrently, and leverage cloud hardware (trading off minor network latency).
- **Minimal Code Change from Local to Remote**: Converting a FastMCP server from local (`test.py` / `main.py`) to remote mainly requires `mcp.run(transport="http", host="0.0.0.0", port=8000)` and testing with `streamable http` in MCP Inspector.
- **FastMCP Cloud Simplifies Deployment**: Pushing your code (`main.py`, `categories.json`, `pyproject.toml`) to GitHub and connecting it on `fastmcp.cloud` (`horizon.prefect.io`) auto-builds and hosts a public `/mcp` URL.
- **Writable Temp Paths + Async `aiosqlite` for Cloud Readiness**: Using `tempfile.gettempdir()` avoids cloud read-only SQLite errors (though persistent production data needs an external DB), while `async`/`await` + `aiosqlite` prevents request blocking across concurrent users.
- **Flexible Claude Desktop Integration & Security Limits**: Connect directly via **Custom Connector** or bridge any remote `/mcp` server over local `stdio` using `FastMCP.as_proxy(...)` in [proxy.py](proxy.py)—while keeping in mind that shared multi-user remote servers require authentication and user isolation.

## Conclusion

Building and deploying a remote MCP server with **FastMCP** and **FastMCP Cloud** takes your MCP tools from a single machine to a globally accessible HTTP endpoint. By building and testing a simple remote server first, connecting it via Claude Desktop, migrating the Expense Tracker with writable storage and non-blocking `aiosqlite`, and bridging access via `FastMCP.as_proxy(...)`, you now understand both the full remote deployment workflow and why multi-user remote servers need custom clients and authentication next.
