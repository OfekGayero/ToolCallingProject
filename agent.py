from logging import config
from typing import Any
import asyncio
from dotenv import load_dotenv
import sys
from pathlib import Path

load_dotenv()

from langchain_anthropic import ChatAnthropic
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

SERVER =  Path(__file__).parent / "mcp_server.py"
# Getting the tools from the mcp server

model = ChatAnthropic(model="claude-sonnet-4-6")



async def run_with_mcp(user_message: str,tools_list:list,agent):
    print(f"User: {user_message}\n")

    # The conversation sent to the agent, starting with the user's request
    agent_input: Any = {
        "messages": [
            {"role": "user", "content": user_message}
        ]
    }

    result = await agent.ainvoke(agent_input)

    for message in result["messages"]:
        if message.type == "ai" and message.tool_calls:
            for call in message.tool_calls:
                print("Tool:", call["name"])
                print("Arguments:", call["args"])


    print("Answer:", result["messages"][-1].content)

# Interactive chat with the llm to get results based on the data and operations in mcp server
async def chat(agent):
    # List of messages the user prompted through the conversation
    messages = []

    while True:
        request = input("Enter a message to send: ")

        if request.strip().lower() == "exit":
            break

        messages.append({
            "role": "user",
            "content": request
        })

        print("Messages sent:", len(messages))

        result = await agent.ainvoke({
            "messages": messages
        })

        messages = result["messages"]

        print("Answer:", messages[-1].content)

async def main():

    # Getting the tools from mcp server
    config = {
        "mcpServers": {
            "courses": {
                "command": sys.executable,
                "args": [str(SERVER), "stdio"]
            }
        }
    }

    async with MCPAdapter(config) as adapter:
        # Storing the tools in a variable
        tools_list = await adapter.list_tools()

    # Create the agent
    agent = create_agent(
        model=model,
        tools=tools_list,
        system_prompt=(
            "You are a helpful course management assistant. "
            "Use the available tools to manage courses, assignments and notes. "
            "Do not add a course that already exists. "
            "Do not add an assignment to a course that does not exist. "
            "Answer in the user's language."
        )
    )

    # Starting conversation with llm
    await chat(agent)

    #Stage 3
    # await run_with_mcp("אילו קורסים אני לומד?", tools_list)
    # await run_with_mcp("הוסיפו את הקורס אתיקה, מרצה ד״ר דוד שטטר, 2 נק״ז", tools_list)
    # await run_with_mcp("לקורס אתיקה הוסיפו מטלה ‘תרגיל בית 1’ לתאריך 15.1, משקל 10", tools_list)
    # await run_with_mcp("הוסיפו את הקורס אתיקה שוב",tools_list)
    # await run_with_mcp("לקורס מערכות הפעלה הוסיפו מטלה ‘תרגיל 1’ לתאריך 20.1, משקל 5",tools_list)
    # await run_with_mcp("מה צריך להגיש בחודש הקרוב?", tools_list)

    # Stage 4

    # for i in range(3):
    #     print(f"\nRequest 4 - Run {i + 1}")
    #     run_request("הוסיפו את הקורס אתיקה שוב")
    #
    # for i in range(3):
    #     print(f"\nRequest 5 - Run {i + 1}")
    #     run_request(
    #         "לקורס מערכות הפעלה הוסיפו מטלה ‘תרגיל 1’ לתאריך 20.1, משקל 5"
    #     )

    # Stage 6
    # run_request("מה המטלות בקורס AI-Driven Programming?")
    # run_request("ומתי צריך להגיש את הראשונה?")

if __name__ == "__main__":
    asyncio.run(main())
