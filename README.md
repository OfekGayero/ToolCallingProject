# Course Assistant

A course management assistant that works in natural language.
The tools run on an MCP server, so any MCP client can use them: our Python code, a LangChain agent and Claude Desktop.
Courses, assignments and notes are stored in JSON files.

## Requirements

- Python 3.10 or newer
- An Anthropic API key (not needed for Claude Desktop)

## Setup (Windows)

```
git clone https://github.com/OfekGayero/ToolCallingProject.git
cd ToolCallingProject
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a file named `.env` in the main folder:

```
ANTHROPIC_API_KEY=your-key-here
```

## Run

Activate the `.venv` in every terminal you open.

### 1. Start the server (terminal 1)

```
python mcp_server.py
```

The server listens on `http://localhost:8001/mcp`. Leave it running for step 2.

### 2. Run the clients that use HTTP (terminal 2)

```
python discover_tools.py
python mcp_loop.py
```

### 3. Run the chat agent

```
python agent.py
```

The agent starts the server by itself over stdio, so step 1 is not needed here.
Type a request, or `exit` to stop. The conversation is remembered until you exit.

### 4. Claude Desktop

Open Settings > Developer > Edit Config, and add the server with your own full paths:

```
{
  "mcpServers": {
    "courses": {
      "command": "C:\\path\\to\\ToolCallingProject\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\ToolCallingProject\\mcp_server.py", "stdio"]
    }
  }
}
```

If the file already has other settings, keep them and add only the `mcpServers` block.
Quit Claude Desktop completely and open it again.

## Files

- `mcp_server.py` - the MCP server with the seven tools (HTTP by default, or stdio)
- `discover_tools.py` - prints each tool's name, description and schema
- `mcp_loop.py` - a manual tool calling loop with the Anthropic API
- `agent.py` - a LangChain chat agent that remembers the conversation
- `data/` - the JSON data files
- `screenshots/` - screenshots of the stage 3 bug and Claude Desktop
- `submission.pdf` - the part 1 submission page
- `submission2.pdf` - the part 2 submission page

## Authors

Ofek Gayero, Amit Garfel