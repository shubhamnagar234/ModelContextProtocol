# The Model Context Protocol Architecture

## Overview

In this tutorial, we dive deep into the Model Context Protocol (MCP) Architecture and break it down from first principles.

We’ll cover:

- The core building blocks of MCP → Host, Client, and Server
- How they communicate and why the Client is essential
- Real-world examples (GitHub, Slack, Google Drive)
- The power of primitives: Tools, Resources, and Prompts
- Standard operations like `tools/list`, `resources/read`, and more
- The role of the Data Layer (JSON-RPC 2.0) and why it’s better than REST
- The Transport Layer and how messages actually move between systems

By the end of this tutorial, you’ll have a crystal-clear understanding of how MCP enables AI chatbots to seamlessly connect with external tools, scale across multiple services, and maintain safe, decoupled communication.

## MCP Architecture

The Model Context Protocol (MCP) architecture is designed to enable AI chatbots (Hosts) to interact seamlessly with external tools and services (Servers). Here is the breakdown of its core components:

- **Host**: This is the AI chatbot or application with which the user interacts. It manages the high-level logic and delegates tasks to external services.
- **Client**: A critical intermediary that facilitates communication between the Host and the Server. The Host does not communicate directly with the server; it uses a Client for each specific server connection, creating a one-to-one relationship.
- **Server**: These are specialized tools or services that perform specific tasks, such as managing GitHub repositories, reading Slack messages, or manipulating Google Drive files.
- **MCP Primitives**: These define how the Host interacts with the Server's capabilities:
  - **Tools**: Actions the AI can request the server to perform (e.g., creating an issue).
  - **Resources**: Structured data sources or documents the AI can read.
  - **Prompts**: Predefined templates or instructions provided by the server to help shape the AI's behavior.
- **Data Layer (JSON-RPC 2.0)**: Acts as the language/grammar for the MCP ecosystem, allowing standardized requests and responses between the Client and Server.
- **Transport Layer**: The mechanism used to move JSON-RPC messages. It supports different modes based on the server type:
  - **STDIO (Standard Input/Output)**: Used for local servers, where the host launches the server as a sub-process on the same machine.
  - **HTTP + SSE (Server-Sent Events)**: Used for remote servers over the internet, enabling communication and streaming responses.

![MCP Architecture](images/mcp_architecture.png)

## Benefits of MCP Architecture

The MCP architecture offers significant benefits by establishing a standardized communication layer. The key advantages highlighted are:

- **Decoupling**: The architecture separates the AI host from external servers. By using individual clients for each server connection, communication remains modular and independent.
- **Scalability**: Because each server connection operates through its own client, the system can scale to handle multiple services (such as GitHub, Slack, and Google Drive) without complex, hard-coded integrations.
- **Safety**: The decoupled nature of the architecture ensures that communication is isolated, reducing potential conflicts or security risks between different connected tools.
- **Parallelism**: The structure allows for concurrent operations, enabling the host to interact with multiple servers simultaneously without bottlenecks.

## MCP Primitives

MCP Primitives are the fundamental components a server offers to a host, defining how they interact and share capabilities. This tutorial categorizes them into three distinct types:

- **Tools**: These are executable actions the AI can request the server to perform. Examples include creating a GitHub issue or searching for files within a directory.
- **Resources**: These are structured data sources or static documents that the AI can read. Unlike tools that perform dynamic actions, resources allow the AI to fetch information, such as reading a repository's README file or database schema.
- **Prompts**: These are predefined templates or instructional guidelines provided by the server to help shape the AI's behavior and improve how it utilizes server functions. By following these templates, the AI can generate more consistent and accurate requests, such as properly formatting bug reports.

## The Prompt Primitives

The Prompt primitive is a mechanism that provides the AI with predefined templates or instructional guidelines to shape its behavior.

**Key aspects include:**

- **Functionality**: It acts as a guideline that helps an AI host learn how to use a server more effectively.
- **Example**: In the context of a bug report, a prompt template can instruct the AI to consistently include specific fields like a title, reproduction steps, expected behavior, and the environment.
- **Operational standard**: There are two standard operations for prompts: `prompts/list`, which provides a set of all available prompt templates, and `prompts/get`, which retrieves a specific template for use.
- **GitHub Server Example (`/create-issue`)**: When a user asks _"Create an issue for a bug: the login button doesn't work."_:
  - **Without a Prompt Template (Too Vague)**:

    ```text
    Title: Login bug
    Body: The login button doesn't work.
    ```

  - **Prompt Template Definition (`issue_report_prompt`)**:

    ```json
    {
      "name": "issue_report_prompt",
      "description": "Write clear, detailed GitHub issues",
      "messages": [
        {
          "role": "system",
          "content": "Always include: Title, Steps to Reproduce, Expected, Actual, Environment"
        }
      ]
    }
    ```

  - **Structured Output Generated with the Prompt**:

    ```markdown
    Title: Bug - Login Button Not Working

    **Steps to Reproduce:**

    1. Open the login page
    2. Enter valid credentials
    3. Click the Login button

    **Expected Behavior:**
    User should be logged in and redirected to dashboard.

    **Actual Behavior:**
    Nothing happens when clicking the Login button.

    **Environment:**
    Chrome 121, macOS 14.2
    ```

![The Prompt Primitives](images/the_prompt_primitives.png)

## Primitives - Standard Operations

The Model Context Protocol (MCP) defines standard operations for interacting with its three primitives (Tools, Resources, and Prompts). These operations allow the client to discover and interact with server capabilities in a structured way:

- **Tools**:
  - `tools/list`: Used by the client to get a list of all functions or actions available on the server.
  - `tools/call`: Used by the client to execute a specific tool with defined arguments.
- **Resources**:
  - `resources/list`: Allows the client to see a list of available static documents or data sources on the server.
  - `resources/read`: Used to fetch and read the content of a specific document or resource.
  - `resources/subscribe`: Enables the client to receive updates if the resource content changes.
  - `resources/unsubscribe`: Stops the client from receiving further updates for a specific resource.
- **Prompts**:
  - `prompts/list`: Client asks: _"What prompt templates do you provide?"_
  - `prompts/get`: Client fetches a specific prompt template.

![Primitives - Standard Operations](images/primitives_standard_operations.png)

## MCP Data Layer

The MCP Data Layer serves as the standardized language and grammar of the Model Context Protocol ecosystem, ensuring that all participants can communicate effectively. It defines the rules and structure for messages exchanged between the Client and the Server.

**Key aspects of the Data Layer include:**

- **JSON-RPC 2.0 Foundation**: The protocol utilizes JSON-RPC 2.0 as the base for its data layer, providing a formal, standardized structure for remote procedure calls.
- **Grammar and Rules**: It establishes the specific format for how requests are constructed and how responses are structured, allowing for consistent interaction regardless of the underlying services.
- **Standardized Communication**: This layer acts as the "contract" that both the client and server agree upon, enabling seamless discovery of tools, reading of resources, and management of prompts.

## JSON RPC 2.0

JSON-RPC 2.0 serves as the foundational data layer for the Model Context Protocol (MCP), providing a standardized grammar for client-server communication.

- **Key Concepts**:
  - **Full Form & Analogy**: JSON-RPC stands for **JavaScript Object Notation – Remote Procedure Call**. Instead of calling `add(2, 3)` locally, you send a request to the server asking it to run `add` with parameters `2` and `3`.
  - **Remote Procedure Calls (RPC)**: The protocol enables a program on one machine to execute functions on another machine, essentially calling a remote procedure.
  - **JSON Integration**: It marries RPC concepts with the simplicity of JSON, creating a standardized structure for requests and responses that developers can easily use.
- **Structure of Communication**:
  - **Request**: Includes the protocol version (`jsonrpc: "2.0"`), the method name to be executed, optional parameters (`params`), and a unique `id` to match the incoming response.

    ```json
    {
      "jsonrpc": "2.0",
      "method": "add",
      "params": [2, 3],
      "id": 1
    }
    ```

  - **Response**: Mirrors the structure with the version and `id`, including either a `result` field containing the output or an `error` object if the request failed (e.g., "Method not found").
    - **Success Response**:

      ```json
      {
        "jsonrpc": "2.0",
        "result": 5,
        "id": 1
      }
      ```

    - **Error Response**:

      ```json
      {
        "jsonrpc": "2.0",
        "error": { "code": -32601, "message": "Method not found" },
        "id": 1
      }
      ```

- **Why JSON-RPC 2.0 for MCP?**:
  - **Lightweight**: Unlike REST APIs that often involve heavy headers and metadata, JSON-RPC is straightforward and easier to debug.
  - **Bi-directional**: It supports two-way communication where either the client or the server can initiate requests.
  - **Transport Agnostic**: It is not bound to a specific transport mechanism; it works seamlessly over various mediums like HTTP, STDIN/STDOUT, and WebSockets.
  - **Batching**: It allows multiple requests to be sent simultaneously within a single payload, improving efficiency.
  - **Notifications**: It supports "fire and forget" messages where no response is expected, which is ideal for updates or subscriptions.

![JSON RPC 2.0](images/json_rpc_2_0.png)

### Example Communication

Common JSON-RPC 2.0 message flows in MCP include:

- **Initial handshake**: Establishing the connection and exchanging capabilities between the Client and Server.
- **Calling a tool**: Sending a `tools/call` request with arguments and receiving the result.
- **Batching**: Grouping multiple JSON-RPC requests into a single payload.
- **Notification**: Sending one-way messages where no response is expected.
- **Error Handling**: Returning structured JSON-RPC error objects (such as `-32601: Method not found`) when a request fails.

### Why JSON RPC for Data Layer?

The choice of JSON-RPC 2.0 for the Model Context Protocol (MCP) data layer, instead of a standard REST API, is based on several key technical advantages:

- **Lightweight Protocol**: Unlike REST APIs, which often require extensive headers, complex metadata, and verbose requests that can be costly and difficult to debug, JSON-RPC provides a very simple and straightforward structure.
- **Bi-directional Communication**: It enables two-way interaction where either the client or the server can initiate requests, a feature not natively central to the traditional REST model.
- **Transport Agnostic**: JSON-RPC is flexible and not tied to any single transport mechanism. It works seamlessly over HTTP, STDIN/STDOUT, and WebSockets, which is crucial for MCP's need to support both local and remote server environments.
- **Batching Support**: It allows the client to send multiple requests in a single payload, improving communication efficiency.
- **Notification Support**: JSON-RPC natively supports "fire-and-forget" notifications, allowing servers to send updates or event alerts to the client without needing an explicit response, which is vital for real-time capabilities like resource subscriptions.

## MCP Transport Layer

The MCP Transport Layer is the mechanism responsible for transmitting messages (specifically JSON-RPC) between the client and the server. It acts as the physical or logical medium for the communication, and its choice depends on the specific deployment environment of the server.

**Key characteristics of the Transport Layer include:**

- **Transport Agnostic**: The protocol is designed to be flexible; because JSON-RPC does not mandate a specific transport, MCP can utilize various media depending on the use case.
- **Local Server Transport (STDIO)**: For servers running locally on the same machine as the host, MCP uses STDIO (Standard Input/Output). The host launches the server as a sub-process, establishing a parent-child relationship that allows the host to send messages directly into the server's standard input and read responses from its standard output.
- **Remote Server Transport (HTTP + SSE)**: For remote servers running on other machines over the internet, MCP uses HTTP combined with SSE (Server-Sent Events). The host sends HTTP POST requests containing JSON-RPC payloads, and SSE is used to facilitate event-driven communication from the server back to the client.

## MCP - Types of Servers

The Model Context Protocol (MCP) categorizes servers into two primary types based on their deployment and connectivity:

- **Local Servers**:
  - These programs run directly on the user's own computer.
  - They are executed by the host as sub-processes on the same machine.
  - **Transport Mechanism**: They communicate with the host using STDIO (Standard Input/Output).
- **Remote Servers**:
  - These are programs running on separate machines, accessible over the internet/network.
  - **Transport Mechanism**: They communicate with the host using HTTP combined with SSE (Server-Sent Events).

This distinction determines the transport layer used for message exchange, although both types utilize the same JSON-RPC 2.0 data layer for communication.

![MCP - Types of Servers](images/mcp_types_of_servers.png)

## Local Servers - STDIO

For local servers, the Model Context Protocol (MCP) uses STDIO (Standard Input/Output) as the primary transport mechanism. This approach allows the host and server to communicate efficiently on the same machine:

- **Built-in Streams**: STDIO refers to the built-in streams every program has:
  - `stdin`: Input the program reads.
  - `stdout`: Output the program writes.
- **Parent-Child Relationship**: The host launches the local server as a sub-process. This creates a direct connection where the host gains control over the server's standard input and standard output streams.
- **Message Exchange**: Communication occurs via JSON-RPC 2.0 messages. The host sends requests directly into the server's Standard Input, and the server returns its responses through Standard Output.
- **Key Benefits**:
  - **High Performance**: Data exchange is extremely fast because it happens between two processes on the same local machine.
  - **Security**: Since no network ports are opened, this method is inherently secure.
  - **Simple Implementation**: It leverages standard input/output streams that are supported natively by almost all programming languages, making it easy to implement.

### How does STDIO work?

This tutorial explains that STDIO (Standard Input/Output) functions as a transport mechanism through a three-step process:

- **Sub-process Launch**: The host launches the local server as a sub-process on the same machine, establishing a parent-child relationship.
- **Stream Control**: By launching the server this way, the host gains direct control over the server's standard input and standard output streams.
- **Message Exchange**: The host sends JSON-RPC 2.0 requests into the server's Standard Input, and the server processes these requests and sends responses back through its Standard Output.

![How does STDIO work?](images/how_does_stdio_work.png)

### Benefits of the STDIO transport

As covered in this tutorial, using STDIO (Standard Input/Output) as a transport mechanism for local servers provides three primary benefits:

- **High Performance**: Because data exchange occurs between two processes on the same machine, the communication is extremely fast.
- **Security**: This method is inherently secure because no network ports are opened, eliminating external attack vectors.
- **Simple Implementation**: It is very easy to implement because standard input/output streams are natively supported by almost all programming languages.

## Remote Servers - HTTP + SSE

For remote servers within the Model Context Protocol (MCP), the transport mechanism relies on HTTP combined with SSE (Server-Sent Events) to enable communication over the internet. This mechanism allows a host to connect to servers running on distant machines.

- **Implementation Details**:
  - **HTTP POST Requests**: The host communicates with the remote server by sending HTTP POST requests. These requests contain the JSON-RPC 2.0 messages within the JSON payload.
  - **Server-Sent Events (SSE)**: SSE serves as an extension to HTTP, specifically facilitating event-driven, one-way communication from the server to the client. It allows the server to stream multiple messages to the client over a single, persistently open connection.
  - **Streaming Capability**: SSE is ideal for scenarios requiring real-time data flow. Instead of sending one large JSON object, the server can stream data in chunks as it becomes ready, providing a responsive experience similar to AI model streaming.
  - **Standard Authentication**: Because it uses standard HTTP, this transport layer supports familiar authentication methods, such as passing API keys, making secure integration straightforward.
- **Key Benefits**:
  - **Universal Reach**: By using HTTP—the most popular application protocol on the internet—MCP can reach servers located anywhere globally.
  - **Efficiency for Long Connections**: SSE is highly effective for long-lived communication channels, ensuring the client receives updates from the server without needing to repeatedly poll for new information.
  - **Protocol Consistency**: Despite using a different transport medium compared to local servers (STDIO), the underlying data layer remains consistent (JSON-RPC 2.0). This decoupling means that the core logic for message formatting does not change regardless of whether the server is local or remote.

![Remote Servers - HTTP + SSE](images/remote_servers_http_sse.png)

## End-to-End Architecture Example

Putting all layers together, a single AI **Host** can run multiple **Clients** concurrently to interact with both local and remote MCP servers using the same **JSON-RPC 2.0** data layer:

- **Local Server Connection**: A Client communicates via **JSON-RPC 2.0 over STDIO** with a local **Filesystem Server** exposing `tools`, `resources`, and `prompts`.
- **Remote Server Connection**: Another Client communicates via **JSON-RPC 2.0 over HTTP + SSE** with a remote **GitHub Server** exposing `tools`, `resources`, and `prompts`.

![End-to-End Architecture Example](images/end_to_end_architecture_example.png)

## Key Takeaways

- **Three Core Components**: MCP separates the AI application (**Host**), one-to-one connection managers (**Clients**), and external capability providers (**Servers**)—enabling **decoupling**, **scalability**, **safety**, and **parallelism**.
- **Three MCP Primitives**: Servers expose **Tools** (`tools/list`, `tools/call`) for actions, **Resources** (`resources/list`, `resources/read`, `resources/subscribe`, `resources/unsubscribe`) for readable data, and **Prompts** (`prompts/list`, `prompts/get`) for reusable instructional templates.
- **JSON-RPC 2.0 Data Layer**: MCP uses JSON-RPC 2.0 rather than REST because it is lightweight, supports bi-directional requests, is transport-agnostic, allows request batching, and natively supports fire-and-forget notifications.
- **Local Transport via STDIO**: Local MCP servers run as sub-processes launched by the Host, communicating over standard input/output streams for high performance, security (no open network ports), and cross-language simplicity.
- **Remote Transport via HTTP + SSE**: Remote MCP servers use HTTP `POST` requests for client-to-server JSON-RPC messages and Server-Sent Events (SSE) for real-time streaming and long-lived connections over the internet.
- **Transport-Agnostic Consistency**: Regardless of whether a server runs locally over STDIO or remotely over HTTP + SSE, the JSON-RPC 2.0 data layer and primitive operations remain unchanged.

## Conclusion

The Model Context Protocol (MCP) architecture brings structure, safety, and scalability to AI-tool integrations by separating responsibilities across **Hosts**, **Clients**, and **Servers**, built on top of a uniform **JSON-RPC 2.0** data layer and flexible **STDIO** or **HTTP + SSE** transport layers. Through standardized primitives (**Tools**, **Resources**, and **Prompts**) and consistent discovery/execution operations, AI applications can interact seamlessly with both local and remote services while keeping their core communication contract identical.
