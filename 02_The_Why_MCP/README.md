# Model Context Protocol - The Why

## Overview

In this tutorial, we explore **why** the Model Context Protocol (MCP) was created and the core problems it solves in modern AI workflows.

We trace the evolution of Large Language Models (LLMs) from the launch of ChatGPT through three waves of adoption—**Pure Wonder**, **Professional Adoption**, and **The API Revolution**—and examine how fragmented, siloed AI tools created a major barrier to building unified AI work partners. Using a real-world software engineering scenario, this tutorial walks through:

- **Context & Fragmentation**: Why AI assistants struggle when project context is scattered across platforms like Jira, GitHub, MySQL, Google Drive, and Slack, leading to manual "Copy-Paste Hell."
- **Function Calling & The Integration Nightmare**: How tool calling automated context retrieval, yet introduced an unsustainable `N x M` custom integration and maintenance burden.
- **Why MCP Matters**: How MCP solves this problem with a standardized Client–Server protocol—reducing complexity from `N x M` to `N + M`, shifting the heavy lifting to the server, and unlocking a growing, interoperable AI ecosystem.

## The Arrival of LLMs

The arrival of Large Language Models (LLMs) is traced back to the release of ChatGPT on November 30, 2022. Its adoption was historic, reaching 1 million users within five days and 100 million users in just two months, outpacing any previous software release.

ChatGPT marked a shift in human-computer interaction, moving away from purely transactional relationships—where we simply press buttons or type commands to get specific results—toward a conversational experience where the computer can act as a thoughtful work partner. The adoption of this technology unfolded in three distinct waves:

- **Pure Wonder**
- **Professional Adoption**
- **The API Revolution**

## Waves of Adoption

The adoption of Large Language Models (LLMs) like ChatGPT occurred in three distinct waves:

- **Wave 1: Pure Wonder**: This phase was driven by user curiosity. People tested the AI with creative and unconventional prompts, such as asking for quantum physics explanations from a cat's perspective, what would happen if gravity worked backwards, or Shakespearean songs about pizza. While it caused a massive surge in social media engagement, it lacked significant professional utility.

- **Wave 2: Professional Adoption**: Users began utilizing LLMs for practical, work-related tasks. Examples included lawyers summarizing 50-page contracts, developers debugging Python functions, and teachers creating lesson plans about photosynthesis. This wave demonstrated the model's potential as a genuine productivity partner, often halving the time required for complex tasks.

- **Wave 3: The API Revolution**: OpenAI released APIs, enabling the integration of AI capabilities into existing enterprise software ecosystems. Major platforms like Microsoft (adding Copilot to Word, Excel, and Outlook) and Google (integrating AI into Gmail, Docs, and Drive) embedded these features directly into daily workflows, making AI tools accessible across various professional environments.

## The Problem of Fragmentation

The Problem of Fragmentation refers to the inefficiency caused by having numerous, isolated AI-enabled tools that cannot communicate with each other. While many platforms like Notion, Slack, and various coding assistants in VS Code have integrated AI, these systems exist in separate 'AI worlds'.

- **Lack of Interoperability**: Each AI tool is unaware of the activities, data, or context happening in other AI tools. For example, a coding assistant has no access to the discussions occurring in Microsoft Teams.
- **Juggling Workflows**: Because information is scattered across these different platforms, users are forced to manually juggle information between various AI worlds to complete even simple tasks, which defeats the vision of having a single, unified, end-to-end AI agent.

## The Vision vs The Reality

The gap between the vision and the reality of AI usage is a core theme in this tutorial:

- **The Vision**: Users originally envisioned having a unified AI partner that could understand their end-to-end work processes, navigate various tools to find solutions, and solve complex problems seamlessly without the user needing to juggle multiple interfaces.
- **The Reality**: Instead of a single, all-encompassing agent, users have ended up with five different AI tools, each siloed within its own environment. This has made the creation of a truly unified agent difficult, primarily due to the complex challenge of managing context across these fragmented platforms.

## What is Context

In the context of AI, Context refers to all the information an AI can access and "see" when it generates a response.

- **Formal Definition**: It is the specific data used by a Large Language Model (LLM) to form an output, which can include conversation history, external documents, or even past messages.
- **Purpose**: Context allows an AI to maintain continuity and relevance; for example, it uses previous conversation history to understand the subject of a follow-up question, such as determining how difficult a topic like Quantum Physics is based on the ongoing discussion.

## Example - Software Engineer

This tutorial uses a real-world software engineering scenario to illustrate the complexity of managing context across multiple systems. In this example, a developer at an EdTech startup is tasked with implementing a Two-Factor Authentication (2FA) feature.

To complete this task, the developer must interact with several disconnected tools, creating a fragmented workflow:

- **Jira**: Used to receive the ticket/requirement for the feature.
- **GitHub**: Accessed to pull the latest code base.
- **MySQL**: Used to study the existing database schema.
- **Google Drive**: Accessed to retrieve necessary security guidelines and documentation.
- **Slack**: Used to communicate with teammates for help or clarification.

This scenario highlights how a single task requires the developer to navigate multiple platforms, making it difficult to assemble all relevant information (context) in one place for an AI to effectively assist.

![Example - Software Engineer](images/example_software_engineer.png)

## Software Engineer workflow with AI

The integration of AI into a software engineering workflow significantly shifts how developers handle tasks. Originally, this workflow relied on manual data assembly, while the later introduction of tools enabled automation.

- **Manual Workflow (The 'Copy-Paste Hell')**:
  Before the rise of specialized AI tools, developers acted as "human APIs." To get AI assistance, a developer had to manually gather context from various sources:
  - **Gathering Information**: Manually copying requirements from Jira, code from GitHub, schemas from MySQL, security documents from Google Drive, and discussions from Slack.
  - **Context Assembly**: Pasting all this scattered information into an AI like ChatGPT before asking a single question.
  - **The Drawbacks**: This approach is extremely time-consuming, unscalable, and requires the developer to constantly manage what the AI remembers versus what it has forgotten.

- **Automated Workflow (Rise of Tools):**
  With the introduction of tools and function calling, the workflow became more streamlined:
  - **Tool Integration**: Companies created specific tools/connectors for enterprise software (e.g., Salesforce, Slack, GitHub, Google Drive) that allow the AI to directly fetch necessary context.
  - **The New Scenario**: Instead of manual copying, the developer simply instructs the AI to check Jira for tasks, fetch code from GitHub, or query MySQL schemas directly.
  - **Efficiency**: This shift allows the AI to see the "entire work" environment, enabling it to act as a more capable work partner and significantly reducing the time required for context assembly.

![Software Engineer workflow with AI](images/software_engineer_workflow_with_ai.png)

## Copy-Paste Hell

"Copy-Paste Hell" refers to the manual, inefficient process developers faced before the introduction of specialized AI tools, where they acted as "human APIs".

- **Manual Assembly**: To get AI assistance, developers had to manually copy requirements, code, database schemas, documentation, and communication history from various platforms like Jira, GitHub, MySQL, Google Drive, and Slack.
- **Context Saturation**: They would then have to paste thousands of lines of information into an AI like ChatGPT before they could even ask a single question.
- **Systemic Issues**: This method was unscalable, extremely time-consuming (where **Context Assembly Time > Development Time**), and forced developers to constantly manage and track what the AI remembered or had already processed.

## The Solution - Function Calling

Introduced by OpenAI in mid-2023, Function Calling is a powerful concept that allows a Large Language Model (LLM) to move beyond simple text-based chat and execute external tasks.

- **How it works**: You provide the LLM with a list of functions and descriptions of what they do. If a user's prompt matches one of these functions, the model identifies the correct task and "calls" the function with the necessary arguments to execute it.
- **The Impact**: This capability allows developers to connect LLMs to various tools, such as web browsers, databases, or weather APIs, enabling the model to retrieve real-time data or perform actions automatically.
- **The Trade-off**: While revolutionary, this approach requires writing custom code for every integration. If an application uses multiple AI agents and many tools, it leads to a complex maintenance "nightmare" of managing countless unique function implementations.

**Example Flow:**

When a user asks *"Read the content of the file `abc.txt`"*, the LLM extracts `name = "abc.txt"` and calls the external function:

```python
def load_file(name):
    ...
```

![The Solution - Function Calling](images/the_solution_function_calling.png)

## The Rise of Tools

The "Rise of Tools" describes the architectural shift in AI development following the introduction of function calling. Instead of simple chat interactions, AI systems evolved into architectures where a Large Language Model (LLM) acts as a central hub, connected to various specialized tools.

- **Tool-Centric Architecture**: LLMs gained the capability to invoke specific tools for distinct tasks, such as running database queries, fetching weather data via APIs, retrieving repository information from GitHub, or performing web searches.
- **Workflow Automation**: Each tool contains internal logic for executing its specific task. The LLM's primary responsibility is to analyze the user's prompt, identify the necessary tool, and trigger the appropriate function.
- **Ecosystem Expansion**: This innovation triggered an explosion of tool development. Companies began creating connectors for enterprise platforms (e.g., Salesforce, Slack, Google Drive) and internal tools for departments like HR, Finance, and IT. AI-first software also emerged, such as Cursor (local file system access), Perplexity (real-time web retrieval), and Claude (computer control), making AI significantly more versatile and integrated into professional workflows.

![The Rise of Tools](images/the_rise_of_tools.png)

## Implication of Tools

The "Implication of Tools" refers to how companies and developers began building specific connectors to integrate their enterprise software with AI, effectively creating a massive ecosystem of capabilities. This evolution focused on enabling AI to pull context directly from professional platforms, rather than relying on manual human intervention.

**Key implications include**:

- **Enterprise Integration**: Companies developed custom integrations for essential tools like Salesforce (for sales history), Slack (for communication channels), Google Drive (for accessing documents), database query tools (for analyzing company data), and GitHub (for code review and pull request management).
- **Internal Operational Efficiency**: Organizations created internal tools to manage specialized data access, such as HR tools for employee data, Finance tools for accounting, Marketing tools for campaigns, and IT tools for infrastructure management.
- **Emergence of AI-First Software**: New platforms were built around these capabilities, such as Cursor (for local file system control), Perplexity (for real-time research retrieval), ChatGPT Plus (introducing browsing, file uploads, and code execution), and Claude (with computer-use capabilities), further embedding AI into daily professional workflows.

## The New Scenario

The "New Scenario" describes how the introduction of tools transformed the developer's experience, replacing manual "Copy-Paste Hell" with an automated workflow where the AI interacts directly with various professional services.

- **Automated Context Fetching**: Instead of manually copying and pasting information from different platforms, the developer can now instruct the AI to interact with necessary tools directly. For instance, the AI can check Jira for new tickets, fetch the latest code from GitHub, query MySQL schemas, retrieve security guidelines from Google Drive , and summarize relevant Slack discussions.
- **Seamless Integration**: Because the AI is connected to these platforms via specialized tools, it can assemble the required context behind the scenes without manual intervention.
- **Enhanced AI Capability**: This approach allows the AI to see the "entire work" environment, enabling it to function as a highly capable work partner that provides relevant help based on a complete understanding of the project's state.

![The New Scenario](images/the_new_scenario.png)

## Problem with Tools

The "Problem with Tools" highlights that while function calling enabled AI to access external context, it created a massive scaling and maintenance challenge known as an "integration nightmare."

**Key issues include**:

- **Exponential Integration Complexity**: For every new AI agent added to an environment, developers must create custom integrations for every single tool. If there are `N` AI chatbots and `M` tools, developers are forced to build `N x M` unique integrations .
- **Development Nightmare**: Each integration requires its own unique authentication method, error handling, and data format translation, which essentially requires hiring a dedicated software team just to manage these connections.
- **Maintenance and Security Risks**: Any change to a service's API (like Google Drive updating its interface) can break all associated integrations, necessitating constant debugging. Furthermore, because API keys and credentials are scattered across dozens of individual files and integrations, maintaining a centralized, secure security model becomes impossible.
- **Resource Waste**: This approach ironically leads to significant wastage of time and money, as the effort spent building and maintaining these endless custom integrations distracts developers from their core product work.

![Problem with Tools](images/problem_with_tools.png)

## Overview of the Problem

The "Overview of the Problem" centers on the unsustainable integration complexity created when multiple AI models need to connect to various external services.

- **The Fragmentation Issue**: Companies often use multiple AI tools (such as Perplexity, Cursor, and ChatGPT) simultaneously. If each of these AI tools requires its own custom integration to connect to services like GitHub, developers face a scenario where every tool builds its own proprietary way to call the same APIs.
- **Inefficiency**: This leads to redundant work, as engineers must build separate integrations for every combination of AI and external service, rather than having a single, universal way to connect them.
- **The Goal**: The ideal solution, which the Model Context Protocol (MCP) aims to address, is to standardize these connections so that a single integration between an AI tool and a service can work universally across different platforms, eliminating the need for fragmented, custom-coded connections.

![Overview of the Problem](images/overview_of_the_problem.png)

## The Solution

The solution introduced to address the integration fragmentation is the Model Context Protocol (MCP).

**How MCP Works**

- **Two-Entity Architecture**: MCP operates using two primary entities: the Client and the Server.
  - **Client**: The AI tool itself (e.g., ChatGPT, Claude, Cursor, or Perplexity) acts as the client.
  - **Server**: The specific service or data source (e.g., GitHub, Google Drive, or Slack) functions as the server.
- **Protocol Standardization**: Instead of custom integrations for every AI-tool-to-service combination, all communication occurs through a standardized language, the Model Context Protocol.

![The Solution](images/the_solution.png)

## MCP

The Model Context Protocol (MCP) is a standardized framework introduced to solve the "integration nightmare" caused by fragmented AI tool connections. Instead of creating `N x M` unique integrations for every AI model and external service, MCP provides a unified way for them to communicate.

- **Core Architecture**
  - **Client**: The AI application itself (e.g., ChatGPT, Claude, Cursor).
  - **Server**: The external service or data source (e.g., GitHub, Google Drive, Slack).
  - **Protocol**: A shared language that enables the Client to interact with the Server without needing custom, service-specific code.

- **Implementation**: Developers use specific SDKs provided by Anthropic to ensure compatibility:

- **MCP Client SDK**: Used for building MCP-compliant AI clients.
- **MCP Server SDK**: Used for creating MCP-compliant servers for various services.

By adopting this standard, services can build one MCP server that works with any MCP-compliant AI client, promoting a more scalable and efficient ecosystem.

![Model Context Protocol (MCP)](images/mcp.png)

## MCP vs Function/Tool Calling

The distinction between MCP (Model Context Protocol) and standard Tool Calling (or function calling) primarily concerns where the logic and integration effort resides.

- **Tool Calling**: In a standard tool-calling setup, the integration burden is split. The company provides a server (often a REST API), and the developer must write custom code within the AI client to handle authentication, data formatting, and interaction logic for every single tool. This leads to fragmented, service-specific code in the client.
- **MCP**: MCP shifts the "heavy lifting" to the server side. The AI client simply connects to the MCP-compliant server using a standardized protocol. Once connected, the client can access the tools provided by the server without needing custom code for each integration.

**Key Differences:**

- **Client Responsibility**: In tool calling, the client must manage individual integration logic. In MCP, the client acts only as a standardized endpoint, leaving the server responsible for business logic, authentication, and data translation.
- **Scalability**: Tool calling requires building `N x M` unique integrations, whereas MCP enables a universal connection model, drastically reducing maintenance and setup time.

**Example (Traditional Client + Server Code):**

- **Client Code** (custom HTTP call, API key management, and parsing):

  ```python
  def get_weather(city: str):
      url = f"https://myweatherapi.com/weather?city={city}&key=API_KEY"
      response = http_get(url)
      data = json_parse(response)
      return f"{city}: {data['temp_c']}°C, {data['condition']}"
  ```

- **Server Code** (raw REST endpoint):

  ```python
  @app.route("/weather")
  def weather_endpoint():
      city = request.args.get("city")
      # Query internal weather database
      result = lookup_weather(city)
      return jsonify(result)
  ```

![MCP vs Function/Tool Calling](images/mcp_vs_function_tool_calling.png)

## MCP vs API

The distinction between MCP (Model Context Protocol) and a standard API (in the context of AI integration) lies in the level of abstraction and the effort required for connection.

- **Standard API Integration**: When connecting an AI model to an external service via a raw API, the developer is responsible for building a custom client-side implementation. This includes managing authentication, handling API rate limits, translating data formats into a structure the LLM understands, and writing error-handling logic for that specific service.
- **MCP (Model Context Protocol)**: MCP acts as a standardized layer on top of these APIs. The MCP Server handles the "heavy lifting," performing the authentication, rate limiting, and data translation internally. The AI client connects to this server using the universal MCP protocol, meaning the client does not need custom, service-specific code to interface with that data source.

In essence, while an API provides the raw data access, MCP provides a standardized, plug-and-play language that allows any AI client to communicate with any MCP-enabled server without writing unique integration logic for every connection.

**Example (MCP Client + Server Code):**

- **Client Code** (calls tools directly via MCP without custom API glue code):

  ```python
  # AI client just calls tools via MCP
  result = call_tool("get_weather", {"city": "London"})
  ```

- **Server Code** (exposes the tool cleanly using the MCP Server SDK):

  ```python
  from mcp.server import Server

  server = Server("WeatherServer")

  @server.tool("get_weather")
  def get_weather(city: str):
      data = lookup_weather(city)
      return {
          "temperature": data["temp_c"],
          "condition": data["condition"]
      }

  server.start()
  ```

![MCP vs API](images/mcp_vs_api.png)

## Server does the Heavy Lifting

In the Model Context Protocol (MCP) architecture, the server is responsible for performing the "heavy lifting," significantly reducing the complexity and workload for the AI client. Unlike traditional tool calling, where the client must handle integration-specific logic, the MCP server manages these tasks internally:

- **Authentication**: Handling secure access to services like GitHub or Google Drive.
- **API Rate Limiting**: Managing the flow of requests to prevent service overload.
- **Data Format Translation**: Converting data into a format that the LLM (Large Language Model) can easily understand and process.
- **Error Handling**: Managing potential failures and returning appropriate error codes to the client.
- **Business Logic**: Executing the core functions of the integrated service.

Because the server handles these responsibilities, the AI client only needs to establish a connection to the server using the standardized MCP language, allowing it to access tools without needing custom code for each integration.

![Server does the Heavy Lifting](images/server_does_the_heavy_lifting.png)

## Benefits of MCP

The Model Context Protocol (MCP) offers several key benefits that address the fragmentation and maintenance issues found in traditional tool-calling approaches:

**Reduced Integration Complexity**: Instead of building `N x M` unique integrations for every AI client-to-service connection, MCP requires only `N + M` connections. Service providers build one standardized MCP server, allowing any MCP-compliant AI client to connect effortlessly.

- **No Maintenance Overhead**: Since the client does not contain custom integration logic, there is no client-side code to maintain. If a service's API changes, the responsibility for updating the integration lies solely with the server provider.
- **Lower Costs and Faster Setup**: Because servers handle the "heavy lifting," developers can connect to existing MCP-compliant services on day one without writing custom boilerplate code for each integration.
- **Improved Security**: MCP allows for a centralized security model. Connections to multiple services can be managed through a single configuration file (such as a JSON file), which is easier to audit and secure than managing scattered API keys and authentication logic across different codebases.

## MCP Ecosystem

The MCP (Model Context Protocol) ecosystem is growing rapidly due to a self-reinforcing network effect. Its growth is driven by several key factors:

- **Support from AI Leaders**: Prominent AI chat platforms like Claude Desktop, Cursor, and Perplexity have publicly committed to supporting MCP.
- **Industry Pressure**: Because major AI tools are adopting MCP, service providers like GitHub, Slack, and Google Drive are facing pressure to offer official MCP servers.
- **Standardization Value**: Companies realize that by building one standardized MCP server, they make their service instantly compatible with any MCP-compliant AI client, eliminating the need for custom integrations.
- **Network Effect**: As more clients become MCP-compliant and more services build MCP servers, the entire ecosystem becomes more valuable. New AI tools can connect to thousands of services on day one without writing custom code, while services reach a wider user base through these AI-integrated workflows.

Consequently, the industry is moving toward MCP as a standard, and organizations that fail to adopt it risk being cut off from this interconnected ecosystem.

## Key Takeaways

- **Three Waves of LLM Adoption**: AI progressed from **Pure Wonder** (curiosity-driven prompts) to **Professional Adoption** (practical productivity gains) and **The API Revolution** (AI embedded directly into everyday enterprise software).
- **Fragmentation & Context Challenges**: Isolated "AI worlds" cannot share context, forcing users to act as "human APIs" in a manual **Copy-Paste Hell** across tools like Jira, GitHub, MySQL, Google Drive, and Slack.
- **The `N x M` Integration Nightmare**: Traditional function calling and raw API integrations require custom code for every AI client (`N`) and external service (`M`), multiplying maintenance overhead, breaking on API updates, and scattering credentials.
- **MCP's `N + M` Client–Server Solution**: By standardizing communication between MCP Clients (AI apps like Claude, Cursor, Perplexity) and MCP Servers (services like GitHub, Slack, Google Drive), each side only needs to implement the protocol once.
- **Servers Do the Heavy Lifting**: Unlike standard tool calling or raw APIs where clients manage glue code, MCP servers encapsulate authentication, rate limiting, data translation, error handling, and business logic.
- **Centralized Security & Network Effect**: MCP enables centralized configuration and auditing while driving a self-reinforcing ecosystem where new AI clients work with existing services from day one.

## Conclusion

The rapid rise of LLMs transformed computers from transactional tools into conversational work partners, yet isolated AI environments prevented them from reaching their full potential. While function calling and custom tool integrations helped developers escape manual "Copy-Paste Hell," they introduced an unsustainable `N x M` integration, security, and maintenance burden. The Model Context Protocol (MCP) resolves this bottleneck by introducing a universal Client–Server standard where servers handle the heavy lifting—making AI integrations scalable (`N + M`), secure, and interoperable across the entire ecosystem.
