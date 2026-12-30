import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()

SERVER = "http://localhost:8001/mcp"


async def run_with_mcp(user_message: str):
    async with streamable_http_client(SERVER) as (r, w):
        async with ClientSession(r, w) as session:
            await session.initialize()

            # 1. Discover tools automatically
            mcp_tools = (await session.list_tools()).tools

            tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.input_schema,
                }
                for t in mcp_tools
            ]

            print(f"User: {user_message}\n")

            messages = [
                {"role": "user", "content": user_message}
            ]

            # 2. Tool-calling loop
            while True:
                response = client.messages.create(
                    model="claude-sonnet-4-6",
                    max_tokens=1024,
                    tools=tools,
                    messages=messages,
                )

                # 3. Execute requested tools
                if response.stop_reason == "tool_use":
                    tool_results = []

                    for block in response.content:
                        if block.type == "tool_use":
                            print(f"Calling {block.name}({block.input})")

                            result = await session.call_tool(
                                block.name, block.input
                            )

                            print(result.content)

                            tool_results.append({
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content":
                                result.model_dump_json(by_alias=True,exclude_none=True)
                            })

                    messages.append({
                        "role": "assistant",
                        "content": response.content,
                    })

                    messages.append({
                        "role": "user",
                        "content": tool_results,
                    })

                # 4. Final answer
                elif response.stop_reason == "end_turn":
                    final_text = "".join(
                        block.text
                        for block in response.content
                        if block.type == "text"
                    )

                    print(f"\nLLM: {final_text}")
                    break

                else:
                    raise RuntimeError(
                        f"Unexpected stop reason: {response.stop_reason}"
                    )


if __name__ == "__main__":
    asyncio.run(run_with_mcp("אילו קורסים אני לומדת?"))

    asyncio.run(
        run_with_mcp("מה המטלות בקורס Data Structures?")
    )