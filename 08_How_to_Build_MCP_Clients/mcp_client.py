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


    named_tools = {}
    for tool in tools:
        named_tools[tool.name] = tool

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


if __name__ == '__main__':
    asyncio.run(main())