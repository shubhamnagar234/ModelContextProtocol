# How to connect MCP Servers to Claude Desktop

## Overview

In this tutorial, we continue our MCP (Model Context Protocol) series and move into the How part. So far, we’ve covered Why MCP is needed and What MCP actually is (its architecture and lifecycle).

Now, we begin the practical part: How to use MCP in real projects. In this first “How” tutorial, we’ll use Claude Desktop (as the client) and connect it with 4 different MCP servers — two local and two remote:

- **Local Servers**: File System, Manim
- **Remote Servers**: Google Drive, X (Twitter)

You’ll also learn about connectors vs. config files, why both options exist, and how connectors make MCP integration easier, safer, and more consistent.

By the end of this tutorial, you’ll see how to install Claude Desktop, set up access to different directories, and practically experience MCP server communication using ready-made tools.

## Strategy

This tutorial outlines a strategy for integrating MCP (Model Context Protocol) servers with Claude Desktop using a client-server architecture.

To provide a comprehensive experience with MCP, the plan involves connecting to four different servers:

- **Local Servers**:
  - **File System Server**: To manage local directories.
  - **Manim Server**: For mathematical visualizations.
- **Remote Servers**:
  - **Google Drive**: For managing cloud-based documents.
  - **X (Twitter)**: For reading and posting tweets.

The approach covers two methods for these connections: using built-in connectors (for ease of use and safety) and using JSON configuration files (for custom or specific server integrations).

**Implementation Progression:**

1. **Ready-made Client → Existing Servers**: Connect a ready-made client like **Claude Desktop** to already existing servers like **Google Drive**.
2. **Ready-made Client → Custom Server**: Connect **Claude Desktop** to **our own MCP Server**.
3. **Custom Client → Custom Server**: Build **our own MCP Client** and connect it to **our own MCP Server**.

![Strategy](images/strategy.png)

## Plan of Action

The plan of action in this tutorial covers the practical implementation of MCP (Model Context Protocol) with Claude Desktop in several steps:

- **Installation**: The first step is to download and install Claude Desktop on the local machine.
- **Local Server Integration**: Connect two local MCP servers:
  - **File System Server**: For directory manipulation.
  - **Manim Server**: For mathematical visualization.
- **Remote Server Integration**: Connect two remote MCP servers:
  - **Google Drive**: For cloud document access.
  - **X (Twitter)**: For reading and posting tweets.

![Plan of Action](images/plan_of_action.png)

## Type of Connections

There are two primary ways to connect MCP servers to an AI host like Claude Desktop:

- **Configuration Files**: This is the manual approach where you edit a JSON configuration file to add server details. This method is flexible and allows users to connect custom or personal servers.
- **Connectors**: This is a built-in, automated feature that allows you to link MCP servers to Claude Desktop without manual configuration, often by simply clicking a button. This method is designed to be easier, safer, and more consistent for non-technical users, acting similarly to an 'App Store' for MCP servers.

![Type of Connections](images/type_of_connections.png)

## What are Connectors

In the context of the Model Context Protocol (MCP) and Claude Desktop, connectors are built-in, automated features that allow you to link an AI host to an MCP server without the need for manual configuration or editing of JSON files.

**Key features and benefits of connectors include:**

- **Ease of Use**: They simplify the connection process, often requiring just a button click rather than technical setup.
- **Safety and Consistency**: Because the underlying integration code is written and managed by the Anthropic team, the connections are generally safer, more stable, and provide a more consistent user experience compared to manual configurations.
- **App Store Analogy**: You can think of connectors like an 'App Store' for MCP servers, where you can browse and directly integrate popular services (such as Google Drive or Gmail) into your AI environment.
- **Built for Non-Technical End-Users**: Most Claude Desktop users simply want Claude to "talk" to their apps (Notion, Google Drive, GitHub, Slack, etc.) without running servers, editing JSON, or worrying about transports.
- **OAuth Behind the Scenes**: The Connector system wraps an MCP server behind the scenes and handles authentication automatically via **OAuth** (such as signing in with Google or GitHub).

![What are Connectors](images/what_are_connectors.png)

## Why not use Connectors always?

Connectors cannot be used for every MCP server due to two main reasons:

- **Resource Constraints and Scalability**: Connectors are curated and managed by the Anthropic team, who must write, host, and maintain the code for every connector—including **OAuth login flows**, **managed security**, **rate limits**, and **guaranteed stability**. With thousands of existing MCP servers and new ones appearing daily, it is not scalable for one company to build, maintain, review, host, and secure every possible server.
- **Preserving the Open Standard**: MCP is designed to be an open standard, allowing anyone to build their own clients and servers. Forcing a requirement where a server must have an official connector before it can be used would centralize control with Anthropic, **close the ecosystem**, make developers dependent on Anthropic to approve or publish servers, and hinder the open nature of the ecosystem. The JSON configuration file approach ensures that developers can build and integrate their own custom servers immediately without waiting for an official connector.

![Why not use Connectors always?](images/why_not_use_connectors_always.png)

## Downloading Claude Desktop

To download and install Claude Desktop, follow these steps:

- **Search**: Go to Google and search for `"Claude Desktop download."`
- **Official Link**: Navigate to the official download page (`https://claude.ai/download`).
- **Select OS**: Choose the installer appropriate for your operating system (available for both macOS and Windows).

  ![Claude Desktop Download Page](images/claude_desktop_download_page.png)

- **Install and Sign In**: Run the installer, complete the installation process, and sign in to your account.

Once installed, the interface is similar to other AI platforms like ChatGPT.

![Claude Desktop Home Screen](images/claude_desktop_home_screen.png)

## Configuration and Demo

This configuration and demonstration focuses on setting up the File System MCP server, which is chosen as the first example of a local server.

**Configuration Process:**

- **Installation**: You install the server via the Claude Desktop interface by navigating to the connector menu and selecting the desired tool.
- **Access Permissions**: After installation, you must explicitly define which directories the server is allowed to access. For the demo, access is granted only to the Desktop directory for security, ensuring the AI cannot manipulate the entire computer.
- **Restarting**: Once configured, you must restart Claude Desktop for the changes and the newly added tools to take effect.

### Filesystem Extension Setup & Demo Walkthrough

1. Click `+` and open **Plugins** in Claude Desktop:

   ![Open Plugins Menu](images/filesystem_open_plugins_menu.png)

2. Browse the **Plugins / Connectors** directory:

   ![Plugins Directory](images/filesystem_plugins_directory.png)

3. Search for `file system` and select the **Filesystem** desktop extension:

   ![Search Filesystem Plugin](images/filesystem_search_plugin.png)

4. Review the available tools and click **Install**:

   ![Install Filesystem Extension](images/filesystem_install_extension.png)

5. Enable the extension and click **Finish setup** (or **Settings**):

   ![Finish Filesystem Setup](images/filesystem_finish_setup.png)

6. Configure **Allowed Directories** (set to your target folder such as `F:\shubham` and click **Save**):

   ![Configured Allowed Directory](images/filesystem_allowed_dir_configured.png)

7. Review saved directory access and granular **Tool permissions**:

   ![Filesystem Tool Permissions](images/filesystem_tool_permissions.png)

8. Ask Claude to check for PDF files in the folder and approve `List Allowed Directories`:

   ![Approve List Allowed Directories](images/filesystem_list_dir_approval.png)

   ![Listed PDF Files Result](images/filesystem_list_pdfs_result.png)

9. Ask Claude to write a Python Fibonacci script, then save it to the allowed folder by approving `Write File`:

   ![Generate Fibonacci Script](images/filesystem_fibonacci_prompt.png)

   ![Approve Write File](images/filesystem_write_file_approval.png)

   ![Saved Python File Confirmation](images/filesystem_write_file_result.png)

10. Verify `fibonacci.py` in File Explorer and open it in VS Code:

    ![File Saved in Explorer](images/filesystem_explorer_saved_file.png)

    ![File Opened in VS Code](images/filesystem_vscode_saved_file.png)

## Manim MCP Server

**GitHub Repository:** [abhiemj/manim-mcp-server](https://github.com/abhiemj/manim-mcp-server)

Manim MCP Demo — an MCP (Model Context Protocol) server that executes Manim animation code and returns the generated video, allowing users to send Manim scripts and receive the rendered animation.

**Features:**

- Executes Manim Python scripts.
- Saves animation output in a visible media folder.
- Allows users to clean up temporary files after execution.
- Portable and configurable via environment variables.

### Installation

**Prerequisites:**

Ensure you have the following installed:

- Python 3.8+
- Manim (Community Version)
- MCP

**Install Manim:**

```bash
pip install manim
```

**Install MCP:**

```bash
pip install mcp
```

**Clone the Repository:**

```bash
git clone https://github.com/abhiemj/manim-mcp-server.git
cd manim-mcp-server
```

### Integration with Claude

Open **Settings → Desktop app → Extensions → Local MCP servers → Edit config** in Claude Desktop:

![Claude Desktop Edit Config](images/manim_claude_settings_edit_config.png)

To integrate the Manim MCP server with Claude, add the following to your `claude_desktop_config.json` file:

```json
{
  "mcpServers": {
    "manim-server": {
      "command": "/absolute/path/to/python",
      "args": ["/absolute/path/to/manim-mcp-server/src/manim_server.py"],
      "env": {
        "MANIM_EXECUTABLE": "/Users/[Your_username]/anaconda3/envs/manim2/Scripts/manim.exe"
      }
    }
  }
}
```

### Finding Your Python Path

To find your Python executable path, use the following command:

- **Windows (PowerShell)**:

  ```powershell
  (Get-Command python).Source
  ```

- **Windows (Command Prompt / Terminal)**:

  ```cmd
  where python
  ```

- **Linux / macOS (Terminal)**:

  ```bash
  which python
  ```

This ensures that Claude can communicate with the Manim MCP server to generate animations dynamically.

### Manim Demo Walkthrough

1. Prompt Claude to create a 2D coordinate grid matrix transformation animation (`A = [[2,1],[1,1]]`):

   ![Manim Animation Prompt](images/manim_animation_prompt.png)

2. Claude generates the `matrix_transformation.py` Manim scene script:

   ![Generated Manim Script](images/manim_generated_script.png)

3. Save `matrix_transformation.py` into `F:\shubham` using the Filesystem integration:

   ![Approve Saving Manim Script](images/manim_save_script_approval.png)

   ![Manim Script Saved Confirmation](images/manim_save_script_result.png)

4. Render the animation and view the output video:

   ```bash
   manim -pql matrix_transformation.py MatrixTransformation
   ```

   ![Rendered Animation Final Frame](images/manim_video_final_frame.png)

## Google Drive MCP Server

To connect **Google Drive** as a remote MCP server using Claude Desktop's built-in **Connectors**:

1. Search for `google drive` in the **Plugins / Connectors** directory:

   ![Search Google Drive Connector](images/gdrive_search_plugin.png)

2. Complete the OAuth sign-in flow to connect Google Drive (`Connected to Google Drive.`):

   ![Google Drive Connector Connected](images/gdrive_connector_connected.png)

3. Ask Claude to summarize a document directly from your Google Drive (e.g., `SOLID_Principles.pdf`):

   ![Google Drive Summarize Prompt](images/gdrive_summarize_prompt.png)

   ![Google Drive Summarize Result](images/gdrive_summarize_result.png)

## Integrating Twitter MCP Server

**GitHub Repository:** [EnesCinr/twitter-mcp](https://github.com/EnesCinr/twitter-mcp)

Here we cover integrating the Twitter (X) MCP server. Although initially mistaken for a remote server, it is a local MCP server that requires specific configuration.

**Steps to integrate:**

- **Developer Account**: You must have an X/Twitter developer account. You can access the developer dashboard to manage your applications.
- **Configuration File**: You need to add the required configuration code to your Claude Desktop JSON configuration file.
- **Credentials**: You must generate and add four specific security keys to the configuration file: API Key, API Secret Key, Access Token, and Access Token Secret. These are obtained from your X developer project portal.
- **Restart**: After saving the configuration, you must restart Claude Desktop for the changes to take effect.
- **Functionality**: Once integrated, the server allows you to search for tweets and post new ones, provided you have the correct account permissions.

This MCP server allows Clients to interact with Twitter, enabling posting tweets, searching Twitter, and reading your home timeline.

### Quick Start

1. Create a Twitter Developer account and get your API keys from the [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard).
2. Add this configuration to your Claude Desktop config file:
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`

   ```json
   {
     "mcpServers": {
       "twitter-mcp": {
         "command": "npx",
         "args": ["-y", "@enescinar/twitter-mcp"],
         "env": {
           "API_KEY": "your_api_key_here",
           "API_SECRET_KEY": "your_api_secret_key_here",
           "ACCESS_TOKEN": "your_access_token_here",
           "ACCESS_TOKEN_SECRET": "your_access_token_secret_here"
         }
       }
     }
   }
   ```

3. Restart Claude Desktop.

That's it! Claude can now interact with Twitter through three tools:

- **`post_tweet`**: Post a new tweet, optionally as a reply (`reply_to_tweet_id`) or with up to 4 images (`media_paths`: local JPG, PNG, GIF, or WEBP files).
- **`search_tweets`**: Search for tweets.
- **`get_home_timeline`**: Get recent tweets from accounts you follow.

#### `get_home_timeline`

Returns your reverse-chronological home timeline (tweets from you and the accounts you follow), newest first. All parameters are optional:

- **`count`**: Number of tweets to return (`1`-`100`).
- **`since_days`**: Only return tweets from the last `N` days, e.g., `1`, `3`, or `7` (max `30`).
- **`start_time`**: Only return tweets created after this ISO 8601 UTC timestamp, e.g., `2024-01-01T00:00:00Z`.

Use either `since_days` or `start_time`, not both.

> **Note:** The home timeline endpoint (`GET /2/users/:id/timelines/reverse_chronological`) is not available on the Free X API tier. You need a paid tier (Basic or higher); on the Free tier this tool returns a Twitter API error.

### Example Usage

Try asking Claude:

- `"Can you post a tweet saying 'Hello from Claude!'"`
- `"Can you post a tweet saying 'New logo!' with the image /Users/me/Pictures/logo.png"`
- `"Can you search for tweets about Claude AI?"`
- `"What have the accounts I follow posted in the last 3 days?"`

### Troubleshooting

Logs can be found at:

- **Windows**: `%APPDATA%\Claude\logs\mcp-server-twitter.log`
- **macOS**: `~/Library/Logs/Claude/mcp-server-twitter.log`

### Development

If you want to contribute or run from source:

- **Clone the repository**:

  ```bash
  git clone https://github.com/EnesCinr/twitter-mcp.git
  cd twitter-mcp
  ```

- **Install dependencies**:

  ```bash
  npm install
  ```

- **Build**:

  ```bash
  npm run build
  ```

- **Run**:

  ```bash
  npm start
  ```

#### Running Evals

The evals package loads an MCP client that then runs the `index.ts` file, so there is no need to rebuild between tests. You can load environment variables by prefixing the `npx` command. Full documentation can be found [here](https://www.mcpevals.io/docs).

```bash
OPENAI_API_KEY=your-key npx mcp-eval src/evals/evals.ts src/index.ts
```

## Weather MCP Server

**GitHub Repository:** [adhikasp/mcp-weather](https://github.com/adhikasp/mcp-weather)

Here we demonstrate integrating the Weather MCP Server. Unlike the other servers, this is a remote MCP server because it operates by fetching data from a remote source via a GitHub path rather than running local files.

**Steps to integrate:**

- **Prerequisites**: Install `uv` on your machine and obtain an AccuWeather API key by creating a free account on their portal.
- **Configuration**: Add the specific configuration snippet provided by the server documentation into your Claude Desktop JSON configuration file.
- **Updates**: In the configuration, paste your AccuWeather API key and update the command to point to your machine's `uvx` executable path.
- **Restart**: Restart Claude Desktop to initialize the new weather tool.

Testing the tool's ability to fetch weather data for Gurgaon can surface API-related errors that may require further debugging.

A simple MCP server that provides hourly weather forecasts using the AccuWeather API.

### Setup

1. Install dependencies using `uv`:

   ```bash
   uv venv
   uv sync
   ```

2. Create a `.env` file with your AccuWeather API key (you can get an API key by registering at [AccuWeather API](https://developer.accuweather.com/)):

   ```env
   ACCUWEATHER_API_KEY=your_api_key_here
   ```

### Running the Server

```json
{
  "mcpServers": {
    "weather": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/adhikasp/mcp-weather.git",
        "mcp-weather"
      ],
      "env": {
        "ACCUWEATHER_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

### API Usage

**Get Hourly Weather Forecast**

Response:

```json
{
  "location": "New Delhi",
  "location_key": "187745",
  "country": "India",
  "current_conditions": {
    "temperature": { "value": 32.2, "unit": "C" },
    "weather_text": "Partly sunny",
    "relative_humidity": 75,
    "precipitation": false,
    "observation_time": "2024-01-01T12:00:00+05:30"
  },
  "hourly_forecast": [
    {
      "relative_time": "+1 hour",
      "temperature": { "value": 32.2, "unit": "C" },
      "weather_text": "Partly sunny",
      "precipitation_probability": 40,
      "precipitation_type": "Rain",
      "precipitation_intensity": "Light"
    }
  ]
}
```

The API provides:

- **Current weather conditions**: Temperature, weather description, humidity, and precipitation status.
- **12-hour forecast with hourly data**:
  - Relative time from current time.
  - Temperature in Celsius.
  - Weather description.
  - Precipitation probability, type, and intensity.

## New MCP Servers

To discover and find new MCP servers, this tutorial recommends using an open-source resource:

- **Awesome MCP Servers**: You can search for `"Awesome MCP Servers"` on Google to find the curated GitHub repository: [Awesome MCP Servers](https://github.com/punkpeye/awesome-mcp-servers).
- **Categorized Discovery**: This list is organized by categories, making it easy to explore different types of servers based on your specific needs or workflows.
- **Integration**: Once you find a server that suits your requirements, you can follow the integration steps—either by using a connector if available or by adding the manual configuration to your Claude Desktop JSON file—as shown throughout this tutorial.

## Key Takeaways

- **Two Ways to Connect MCP Servers**: Claude Desktop supports **built-in connectors** (one-click, curated, safe, "App Store"-style integrations) and **JSON configuration files** (manual setup for custom, local, or community servers).
- **Why JSON Config Remains Essential**: Official connectors cannot scale to cover every server, and relying exclusively on curated connectors would undermine MCP's openness. JSON configs let developers integrate any server immediately.
- **Local vs. Remote Server Setup**: Local servers like **File System** and **X (Twitter)** run on your machine (with explicit directory permissions or developer API credentials), while remote-backed servers like **Weather MCP** can be launched via `uvx` from GitHub with an API key.
- **Restart & Security Best Practices**: Always scope directory permissions tightly (e.g., Desktop-only for File System) and restart Claude Desktop after updating connectors or JSON config files so new tools initialize properly.
- **Discovering More Servers**: Use curated community indexes like **Awesome MCP Servers** to explore categorized MCP servers ready to plug into your workflow.

## Conclusion

Connecting MCP servers to Claude Desktop bridges the gap between MCP theory and hands-on practice. Whether you choose built-in connectors for effortless everyday tools or JSON configuration files for custom and community-built servers like File System, X (Twitter), and Weather, Claude Desktop gives you a flexible client environment to safely grant permissions, wire up external capabilities, and expand your AI workflows with new MCP servers.
