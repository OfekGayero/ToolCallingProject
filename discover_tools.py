import asyncio
from mcp import ClientSession

from mcp.client.streamable_http import streamable_http_client
ASSIGNMENTS_FILE = "assignments.json"
COURSES_FILE = "courses.json"

SERVER = "http://localhost:8001/mcp"

# Function to print all available tools in the server
def print_available_tools(tools):
    for tool in tools:
        print("----------")
        print(f'Name: {tool.name}')
        print(f'Description: {tool.description}')
        print(f'Schema: {tool.input_schema}')

# Function to extract the tools from server and calls to print them
async def discover_tools():
    async with streamable_http_client(SERVER) as (r,w):
        async with ClientSession(r,w) as session:
            await session.initialize()

            mcp_tools = (await session.list_tools()).tools
            print_available_tools(mcp_tools)

def main():
    asyncio.run(discover_tools())

if __name__ == "__main__":
    main()
