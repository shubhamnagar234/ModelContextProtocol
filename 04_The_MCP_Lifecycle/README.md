# The Model Context Protocol Lifecycle

## Overview

In this tutorial, we continue our MCP (Model Context Protocol) series. So far, we’ve covered why MCP is needed and its architecture in detail. Here, we’ll move one step further and explore a very important concept – the MCP Life Cycle.

You’ll learn:

- What an MCP session is and how it works
- The three main stages of the MCP Life Cycle: Initialization, Normal Operation, and Shutdown
- A step-by-step breakdown of how a host, client, and server interact during a session
- Key rules you must follow during initialization to avoid errors
- How version negotiation and capability negotiation take place
- A practical demo using Claude Desktop and a File System server to show you how the process works behind the scenes with JSON-RPC messages

This concept is not just theory – it’s the foundation for when we start coding our own servers and clients later in the series.

## What is MCP Lifecycle?

The MCP (Model Context Protocol) Lifecycle describes the complete sequence of steps that govern how a host (client) and a server establish, maintain, and terminate a connection during a session. A session represents one continuous connection between the client and the server.

The lifecycle consists of three primary stages:

- **Initialization Phase**: This is the first interaction where the client and server connect, exchange protocol versions, and negotiate capabilities. It follows a three-step process:
  - **Step 1**: The client sends an `initialize` request containing its protocol version, capabilities, and implementation information.
  - **Step 2**: The server responds with its own protocol version, capabilities, and implementation info.
  - **Step 3**: The client sends an `initialized` notification to confirm the connection is ready for normal operation.
- **Normal Operation Phase**: Once initialized, the client and server exchange messages to perform tasks based on the previously negotiated capabilities. This phase often starts with capability discovery, where the client queries the server for its available tools, resources, and prompts.
- **Shutdown Phase**: This phase terminates the session. It is typically initiated by the client and relies on the transport layer (STDIO or HTTP) rather than JSON-RPC messages.

![What is MCP Lifecycle?](images/what_is_mcp_lifecycle.png)

## Stages of MCP Lifecycle

The MCP Lifecycle consists of three primary stages that govern the session between a client and a server:

- **Initialization Phase**: The first interaction where the parties connect, check protocol compatibility, and negotiate capabilities.
- **Normal Operation Phase**: The active phase where the client and server exchange messages to perform tasks, such as tool calling, based on the capabilities negotiated during initialization.
- **Shutdown Phase**: The final stage that terminates the continuous connection. This is typically initiated by the client and managed by the transport layer.

![Stages of MCP Lifecycle](images/stages_of_mcp_lifecycle.png)

## Initialization Phase

The Initialization Phase is the mandatory first interaction between a client and a server in the MCP Lifecycle. During this phase, both parties perform a "handshake" to ensure protocol compatibility and negotiate available capabilities. This phase is broken down into three specific steps:

- **Step 1 (Client Request)**: The client sends an `initialize` request to the server. This message contains the client's MCP protocol version, its capabilities (such as `roots` or `sampling`), and its implementation information (client name and version).
- **Step 2 (Server Response)**: Upon receiving the request, the server responds with its own protocol version, its supported capabilities (such as `tools`, `resources`, or `prompts`), and its own implementation information (server name and version).
- **Step 3 (Client Notification)**: Once the connection is confirmed, the client sends an `initialized` notification back to the server. Unlike the previous request, this notification does not require an ID, as it serves as a final confirmation that the connection is successful and ready for normal operations.

**Crucial Rules during Initialization:**

- **Request Restrictions**: The client must not send any requests other than `ping` until the server has responded to the `initialize` request.
- **Server Restrictions**: The server should not send any requests other than `ping` or logging notifications until it has received the `initialized` notification from the client.

## Initialization Phase - Step 1

In Step 1 of the Initialization Phase, the client initiates the connection by sending an `initialize` request to the server. This request is a critical part of the "handshake" process and includes three primary pieces of information:

- **MCP Protocol Version**: The client communicates the protocol version it is currently using, which is checked against the server's version for compatibility.
- **Client Capabilities**: The client declares what features it supports, such as `roots` (providing access to local directories) or `sampling` (allowing the server to leverage the client's AI capabilities).
- **Implementation Information**: The client provides details about itself, including its name and version, to help the server identify the client type it is interacting with.

**Example `initialize` Request:**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-03-26",
    "capabilities": {
      "roots": { "listChanged": true },
      "sampling": {}
    },
    "clientInfo": { "name": "IDEPlugin", "version": "1.0.0" }
  }
}
```

![Initialization Phase - Step 1](images/initialization_phase_step_1.png)

## Initialization Phase - Step 2

In Step 2 of the Initialization Phase, the server responds to the client's `initialize` request. This response mirrors the information provided by the client and is essential for confirming the session parameters. The response includes three key components:

- **Protocol Version**: The server communicates its own MCP protocol version, allowing both parties to verify that they are compatible.
- **Server Capabilities**: The server informs the client of its supported features, such as `tools` (callable functions), `resources` (data access), or `prompts` (predefined tasks).
- **Implementation Information**: The server provides details regarding its name and current version, which helps the client identify the server it is connected to.

**Example `initialize` Response:**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2025-03-26",
    "capabilities": {
      "tools": { "listChanged": true },
      "resources": {
        "listChanged": true,
        "subscribe": true
      }
    },
    "serverInfo": { "name": "FileSystemServer", "version": "2.5.1" },
    "instructions": "Server is ready to accept commands"
  }
}
```

![Initialization Phase - Step 2](images/initialization_phase_step_2.png)

## Initialization Phase - Step 3

In Step 3 of the Initialization Phase, the client sends an `initialized` notification to the server.

This step serves as the final confirmation that the connection is successful and both parties are ready for normal operations. Unlike the previous steps, this notification does not require an ID, as it is a one-way signal to the server. Once this message is sent, the client and server are fully connected for the duration of the session.

**Example `notifications/initialized` Notification:**

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/initialized"
}
```

![Initialization Phase - Step 3](images/initialization_phase_step_3.png)

## Important Rules

During the Initialization Phase, there are two crucial rules to ensure the connection between the client and server is established correctly:

- **Client Restrictions**: The client must not send any requests other than `ping` until the server has responded to the initial `initialize` request.
- **Server Restrictions**: The server must not send any requests other than `ping` or logging notifications before receiving the final `initialized` notification from the client.

Adhering to these rules prevents system crashes and ensures a proper "handshake" occurs between both parties.

## Version Negotiation

Version negotiation is a critical part of the initialization phase where the client and server confirm they are using compatible versions of the MCP protocol. Because MCP is an evolving protocol, this check ensures both parties can communicate effectively without encountering errors during normal operations.

If the server's protocol version is not supported by the client, the connection will be terminated immediately after the initialization attempt, and no further communication will occur between them.

**Example Version Negotiation:**

- **Client Request (`2025-03-26`)**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2025-03-26",
      "capabilities": {},
      "clientInfo": { "name": "IDEPlugin" }
    }
  }
  ```

- **Server Response (`2024-11-05`)**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 1,
    "result": {
      "protocolVersion": "2024-11-05",
      "capabilities": {},
      "serverInfo": { "name": "FileSystemServer" }
    }
  }
  ```

- **Supported Versions List**:

  ```python
  SUPPORTED_PROTOCOL_VERSIONS = ["2025-03-26", "2024-11-05"]
  ```

![Version Negotiation](images/version_negotiation.png)

## Capability Negotiation

During the Initialization Phase, capability negotiation allows the client and server to establish which protocol features will be available for the duration of the session. This process ensures that both parties understand what can be demanded of the other, effectively setting expectations for future communication.

When the server responds to the initial `initialize` request in Step 2, it explicitly declares its capabilities to the client. Specifically, the server informs the client if it supports:

- **Tools**: Callable functions or actions the client can execute through the server.
- **Resources**: Static documents or data that the client can retrieve.
- **Prompts**: Templates or guidelines that help the client understand how to effectively interact with and utilize the server's functionality.
- **Logging**: Support for sending structured log messages from the server to the client.

**Full Capability Breakdown:**

- **Client Capabilities**: `roots`, `sampling`, `elicitation`
- **Server Capabilities**: `prompts`, `resources`, `tools`, `logging`
- **Sub-capabilities**: `listChanged`, `subscribe`

While this exchange in the initialization phase sets the high-level expectations, the client will subsequently perform Capability Discovery in the operation phase to retrieve the granular lists of specific tools, resources, and prompts available.

![Capability Negotiation](images/capability_negotiation.png)

## Operation Phase

The Operation Phase follows the successful initialization of an MCP session. During this phase, the client and server exchange messages in accordance with the capabilities negotiated during the handshake.

**Key activities include:**

- **Capability Discovery**:
  - Once initialized, the client automatically attempts to discover the specific features provided by the server. It does this by sending requests to list available tools (`tools/list`), resources (`resources/list`), and prompts (`prompts/list`).
  - The server responds with a detailed schema for each capability it supports. If the server does not support a specific requested capability, it returns a `"Method Not Found"` error.
- **Execution and Interaction**:
  - After mapping the server's capabilities, the client's host can map user requests to the most appropriate tool or resource.
  - The client executes specific tasks by hitting endpoints such as `tools/call`. For example, if a user asks to read a file, the client invokes the corresponding tool with the necessary arguments, and the server returns the requested data.

Throughout the operation phase, both parties must strictly respect the negotiated protocol version and only utilize the features that were successfully agreed upon during initialization.

### Capability Discovery

Capability Discovery is the first part of the Operation Phase, where the client determines the specific features available on the server. Although the server states it supports capabilities like tools, resources, or prompts during initialization, the client needs the specific lists and schemas for these to interact with them.

- **How it works**: The client automatically sends JSON-RPC requests using methods like `tools/list`, `resources/list`, or `prompts/list`.
- **Server Response**: The server returns a detailed list of what it supports, including descriptions and required input schemas for tools.
- **Error Handling**: If the client requests a list for a capability the server doesn't actually support, the server will return a `"Method Not Found"` error.
- **Outcome**: This information is stored by the client's host, which allows it to map future user tasks to the correct tools or resources.

**Example `tools/list` Request & Response:**

- **Request**:

  ```json
  { "jsonrpc": "2.0", "id": 2, "method": "tools/list" }
  ```

- **Response**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 2,
    "result": {
      "tools": [
        { "name": "listRepos", "description": "List user/org repositories" },
        {
          "name": "getFile",
          "description": "Read a file from a repo (path@ref)"
        },
        { "name": "searchCode", "description": "Search code across repos" },
        { "name": "createIssue", "description": "Open a GitHub issue" },
        { "name": "listPRs", "description": "List pull requests for a repo" }
      ]
    }
  }
  ```

### Tool Calling

Tool calling is the second step of the Operation Phase. Once the client has discovered and mapped the server's available tools, it can execute specific user tasks by invoking these tools.

- **How it works**: When a user submits a request (e.g., `"read a file"`), the client host identifies the most suitable tool from the stored list and sends a `tools/call` request to the server.
- **Request Structure**: The request includes the specific tool name and the necessary arguments for it to perform its function.
- **Execution**: The server processes the request and returns the result (e.g., the content of the requested file) back to the client.

**Example `tools/call` Request & Response:**

- **Request**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "getFile",
      "arguments": {
        "owner": "campusx-official",
        "repo": "mcp-examples",
        "path": "README.md",
        "ref": "main"
      }
    }
  }
  ```

- **Response**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 3,
    "result": {
      "content": "# MCP Examples\nThis repo contains MCP examples...",
      "encoding": "utf-8",
      "sha": "f3c0..."
    }
  }
  ```

![Operation Phase](images/operation_phase.png)

## Shutdown Phase

The Shutdown Phase is the final stage of the MCP Lifecycle, where the session between the client and server is terminated.

**Key characteristics of this phase include:**

- **Termination Trigger**: The shutdown is typically initiated by the client (e.g., closing the host application like Claude Desktop), rather than the server.
- **No JSON-RPC**: Unlike the initialization and operation phases, no JSON-RPC messages are exchanged to perform the shutdown.
- **Transport Layer Responsibility**: The responsibility for closing the session rests with the transport layer, which varies depending on the connection type:
  - **STDIO (Local Servers)**: The client closes the input stream (`stdin`) to the server's process. If the server does not exit, the client sends a `SIGTERM` signal (terminate) and, if it remains unresponsive, a `SIGKILL` signal.
  - **HTTP (Remote Servers)**: The client simply terminates the existing HTTP connection to the server.

### Shutdown in STDIO

For local servers using the STDIO transport, the shutdown process is handled by the client, which manages the server as a sub-process.

**The Shutdown Steps for STDIO:**

- **Close Input Stream**: The client first closes the server's input stream (`stdin`) to signal that it should terminate.
- **Wait for Exit**: The client then waits for the server to exit gracefully.
- **Signal `SIGTERM`**: If the server remains running, the client sends a `SIGTERM` (signal terminate) to the operating system to politely request the server to shut down.
- **Signal `SIGKILL`**: As a final resort, if the server remains unresponsive, the client sends a `SIGKILL` (signal kill) to force the process to stop.

**Server-Side Cleanup Steps:**

- **Close Output Stream**: The server closes its output stream to the client.
- **Exit Process**: The server process terminates cleanly.

### Shutdown in HTTP

For remote servers utilizing the HTTP transport, the shutdown process is simplified compared to STDIO:

- **Client-Initiated Shutdown**: This is the common case where the client simply closes the active HTTP connection to the server.
- **Server-Initiated Shutdown**: If a remote server shuts down unexpectedly (e.g., due to overloading or a crash), it will close the HTTP connection from its side.
- **Client Resilience**: In the event of a server-side disconnect, the client should be prepared to detect the dropped connection and handle it appropriately, such as by closing any pending tasks gracefully or attempting to reconnect.

![Shutdown Phase](images/shutdown_phase.png)

## Special Cases

The MCP lifecycle generally follows a standard flow of Initialization, Operation, and Shutdown. However, there are special case scenarios that may occur during a session:

- **Pings**: A lightweight request-response method used by either the client or server to check if the other side is still active and the connection is responsive. It is useful during initialization or to prevent connections from being silently dropped by firewalls or operating systems during periods of inactivity.
- **Error Handling**: MCP uses standard JSON-RPC error objects, consisting of an error code, a human-readable message, and optional data to signal issues like invalid arguments, protocol mismatches, or internal server failures.
- **Timeout**: A mechanism to prevent requests from hanging indefinitely. If a server takes longer than a predefined threshold to respond, the client triggers a timeout, sends a cancellation notification, and stops waiting for the response to free up resources.
- **Cancellation**: An explicit notification sent by the client to the server to halt the processing of a specific ongoing request (e.g., when a timeout is reached).
- **Progress Notifications**: A way for the server to provide real-time updates to the client during long-running tasks, such as scanning large codebases, ensuring a better user experience by showing how much of a task is complete.

## Pings

In the Model Context Protocol (MCP), Pings are a lightweight request-response method designed to verify the connectivity and responsiveness between a client and a server.

**Key Purposes of Pings:**

- **Connectivity Check**: They allow either the client or the server to confirm that the other party is still "alive" and responding to requests.
- **Connection Maintenance**: During periods of inactivity in long-running sessions, sending periodic pings prevents the connection from being silently dropped by operating systems, proxies, or firewalls.
- **Pre-Initialization Utility**: Pings can be used to check if the other side is reachable before fully proceeding with the initialization phase.

When a ping request is sent, the recipient must respond, confirming the connection is active.

**Example `ping` Request & Response:**

- **Request**:

  ```json
  { "jsonrpc": "2.0", "id": 42, "method": "ping" }
  ```

- **Response**:

  ```json
  { "jsonrpc": "2.0", "id": 42, "result": {} }
  ```

### When is Ping used?

In the Model Context Protocol (MCP), pings are used in two primary scenarios:

- **Before Initialization**: Pings can be used to verify that the other party is reachable and responsive before proceeding with the full initialization phase.
- **Connection Maintenance**: During long sessions with periods of inactivity, either the client or server can send periodic pings. This prevents the connection from being silently dropped by firewalls, proxies, or the operating system, which might otherwise assume the connection is no longer needed.

![Pings](images/pings.png)

## Error Handling

In the Model Context Protocol (MCP), Error Handling defines how the host and server signal that an issue has occurred during a request. MCP adopts the standard JSON-RPC error object format to maintain consistency with other distributed systems.

- **Common Error Scenarios**:
  - **Protocol Mismatch**: Occurs during the initialization phase if the client and server versions are incompatible.
  - **Method Not Found**: When calling a method that the server does not support or has not negotiated.
  - **Invalid Arguments**: Sending incorrect parameters to a tool.
  - **Internal Server Failure**: Issues during request processing or server-side crashes.
  - **Timeouts**: Requests exceeding the allowed waiting period.
  - **Malformed JSON**: Issues with message syntax.
- **Error Object Structure**: The error object contains three primary components:
  - **Code (Integer)**: Specifies the type of error.
  - **Message (String)**: Provides a human-readable explanation of the error.
  - **Data (Optional)**: Additional information useful for debugging.
- **Standard Error Codes (JSON-RPC)**:
  - `-32601`: Method not found.
  - `-32602`: Invalid parameters.
  - `-32600`: Invalid request.
  - `-32700`: Parse error (invalid JSON).

### Error Object Structure

In the Model Context Protocol (MCP), the Error Object follows the standard JSON-RPC structure. It is included within the response when an issue occurs during a request, consisting of three specific components:

- **Code (Integer)**: A specific identifier that indicates the type of error that occurred.
- **Message (String)**: A human-readable explanation providing context on what went wrong, which is useful for identifying the nature of the error.
- **Data (Optional)**: Additional information that may be provided to assist with debugging or troubleshooting the specific request.

**Example Error Response:**

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "error": {
    "code": -32601,
    "message": "Method not found",
    "data": { "extra": "optional info" }
  }
}
```

### Common Error Codes

The Model Context Protocol (MCP) uses standard JSON-RPC error codes to communicate issues. Some of the common error codes include:

- `-32601` (**Method not found**): Occurs when the requested method does not exist or is not supported by the server.
- `-32602` (**Invalid parameters**): Indicates that the parameters provided for a method call are incorrect (e.g., passing a path when a file is expected).
- `-32600` (**Invalid request**): Triggered when the JSON-RPC request is malformed or invalid.
- `-32700` (**Parse error**): Occurs when the request body is not valid JSON.

Additionally, error codes above `32,000` are reserved for specific application-level issues, such as authentication failures, rate limit exceedances, or internal server errors.

**Error Code Reference with Examples:**

| Error Code         | Name                  | Meaning                                                       | Example                                                                    |
| ------------------ | --------------------- | ------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `-32601`           | Method not found      | Called a method that doesn't exist or wasn't advertised       | Host calls `prompts/list` but server never advertised `prompts`            |
| `-32602`           | Invalid params        | Request sent with wrong or missing parameters                 | Tool expects `{ "path": "..." }`, but client sends `{ "file": "..." }`     |
| `-32600`           | Invalid Request       | Malformed JSON-RPC request structure                          | Missing required fields like `jsonrpc` or `method`                         |
| `-32700`           | Parse error           | JSON could not be parsed                                      | Request body is not valid JSON                                             |
| `-32000 and above` | Server-defined errors | Custom errors defined by the server (implementation-specific) | Authentication failure, rate limit exceeded, quota errors, internal issues |

![Error Handling](images/error_handling.png)

## Timeout

In the Model Context Protocol (MCP), a Timeout is a protective mechanism that ensures requests do not remain pending indefinitely.

- **Purpose of Timeouts**:
  - **Handling Unresponsive Servers**: It protects the client from waiting endlessly when a server is overloaded or unresponsive.
  - **Resource Management**: It allows the client to free up memory, CPU, and other resources that were being held for a request that is unlikely to complete.
  - **User Feedback**: It enables the client to inform the user that an issue has occurred, preventing the interface from appearing frozen.
- **How Timeouts Work**:
  - **Setting the Threshold**: When building a client using an MCP SDK, developers can configure a timeout limit (e.g., 30 seconds) on a per-request basis.
  - **Triggering**: If the server fails to respond within the defined duration, the client's SDK triggers the timeout.
  - **Cancellation**: Upon triggering, the client sends a cancellation notification to the server, instructing it to stop processing the specific request.
- **Server Requirement**: Once cancelled, the server must stop processing that request and must not return a result.

### Cancellation

In the Model Context Protocol (MCP), Cancellation is a mechanism used by the client to stop a previously requested, long-running task that is no longer needed (e.g., due to a timeout).

**How Cancellation Works:**

- **Notification**: When a request exceeds a defined time threshold, the client sends a `notifications/cancelled` JSON-RPC notification to the server.
- **Parameters**: The notification includes the `requestId` of the specific task that should be stopped, along with a reason for the cancellation (e.g., `"request timed out"`).
- **Server Action**: Upon receiving this notification, the server is expected to cease processing the identified request, effectively freeing up resources.

**Example Cancellation Flow:**

- **Initial Request**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": "7",
    "method": "tools/call",
    "params": {
      "name": "searchCode",
      "arguments": { "query": "MCP" },
      "_meta": { "progressToken": "tok-7" }
    }
  }
  ```

- **Cancellation Notification**:

  ```json
  {
    "jsonrpc": "2.0",
    "method": "notifications/cancelled",
    "params": { "requestId": "7", "reason": "Timeout exceeded (30s)" }
  }
  ```

![Timeout and Cancellation](images/timeout.png)

## Progress Notification

In the Model Context Protocol (MCP), Progress Notifications are used to provide the client with real-time feedback on the status of long-running tasks. This allows the user to understand how much of a request has been completed and how much work remains, significantly improving the user experience.

**How Progress Notifications Work:**

- **Token Assignment**: When a client sends a request (e.g., scanning a repository for vulnerabilities), it includes a `progressToken` in the request's `_meta` field.
- **Periodic Updates**: As the task progresses, the server sends `notifications/progress` messages back to the client associated with that specific token.
- **Content**: Each notification contains the current progress status, such as the number of items processed versus the total (e.g., `"600 out of 1000 files"`), allowing the client to update a progress bar or status indicator for the user.

**Example Progress Notification Flow:**

- **Request with `progressToken`**:

  ```json
  {
    "jsonrpc": "2.0",
    "id": 7,
    "method": "tools/call",
    "params": {
      "name": "searchCode",
      "arguments": { "query": "MCP lifecycle" },
      "_meta": { "progressToken": "tok-7" }
    }
  }
  ```

- **Progress Notification from Server**:

  ```json
  {
    "jsonrpc": "2.0",
    "method": "notifications/progress",
    "params": {
      "progressToken": "tok-7",
      "progress": 60,
      "total": 100,
      "message": "Searching 600 of 1000 files"
    }
  }
  ```

![Progress Notification](images/progress_notification.png)

## Key Takeaways

- **Three-Stage Lifecycle**: Every MCP session progresses through **Initialization** (handshake), **Normal Operation** (discovery and execution), and **Shutdown** (transport-level termination).
- **Three-Step Initialization Handshake**: The client sends `initialize` (protocol version, capabilities, implementation info), the server replies with its version and capabilities, and the client confirms with an `initialized` notification (no ID).
- **Strict Initialization Rules**: Before initialization completes, the client can only send `ping` requests, and the server can only send `ping` or logging notifications—preventing protocol errors and mismatches.
- **Discovery Before Execution**: In the Operation Phase, the client discovers concrete schemas via `tools/list`, `resources/list`, and `prompts/list` before invoking actions like `tools/call`.
- **Transport-Driven Shutdown**: Shutdown uses no JSON-RPC messages; local **STDIO** sessions close `stdin` and escalate to `SIGTERM` / `SIGKILL` if needed, while remote **HTTP** sessions close the connection directly.
- **Built-in Reliability Mechanisms**: MCP handles real-world edge cases cleanly through **Pings** (liveness and keep-alive), standard **JSON-RPC Error Objects** (`-32601`, `-32602`, `-32600`, `-32700`), **Timeouts** paired with `notifications/cancelled`, and **Progress Notifications** (`notifications/progress` with `progressToken`).

## Conclusion

The Model Context Protocol (MCP) Lifecycle defines a predictable, fault-tolerant contract for how AI hosts, clients, and servers start, operate, and end a session. By combining strict version and capability negotiation during initialization, structured capability discovery and tool execution during normal operations, transport-level shutdown for STDIO and HTTP, and built-in safeguards like pings, standardized error codes, timeouts, cancellations, and progress notifications, MCP gives developers a reliable foundation for building production-ready servers and clients.
