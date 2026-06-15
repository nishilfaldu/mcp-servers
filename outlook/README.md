# Outlook MCP Server

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Microsoft Graph](https://img.shields.io/badge/Microsoft%20Graph-0078D4?style=flat-square&logo=microsoft&logoColor=white)](https://learn.microsoft.com/en-us/graph/)

A FastAPI server that exposes Microsoft Outlook email management as LLM-callable
tools via the [Microsoft Graph API](https://learn.microsoft.com/en-us/graph/),
following the same tool/registry pattern as the other servers in this repo (see
the [repo README](../README.md)).

## Tools

| Tool | What it does |
|------|--------------|
| `list_emails` | List emails from a folder (inbox, sent, drafts, …) |
| `get_email` | Get full email details, including body and attachments |
| `search_emails` | Search by keyword, sender, attachments, and more |
| `send_email` | Send a new email (supports CC, BCC, HTML) |
| `reply_email` | Reply or reply-all to an email |
| `move_email` | Move an email between folders |
| `mark_read` | Mark an email read or unread |
| `delete_email` | Delete an email (moves to Deleted Items) |
| `empty_inbox` | Delete all inbox emails (optional read-only filter) |
| `list_folders` | List all mail folders |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # add your Microsoft Graph access token
```

### Microsoft Graph setup

1. Register an app in [Azure AD](https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade).
2. Grant these Microsoft Graph permissions: `Mail.Read`, `Mail.ReadWrite`,
   `Mail.Send`, `MailboxSettings.Read`.
3. Obtain an access token (Graph Explorer for development, or an OAuth 2.0 flow
   for production) and add it to `.env`.

## Running

```bash
python main.py    # http://localhost:8000
# or: uvicorn main:app --reload
```

## API

| Endpoint | Purpose |
|----------|---------|
| `GET /tools/list` | List all registered tools |
| `POST /tools/call` | Execute a tool |

The access token is passed per call, keeping the server stateless:

```json
POST /tools/call
{
  "tool": "send_email",
  "args": {
    "to": "recipient@example.com",
    "subject": "Hello from Outlook MCP",
    "body": "This is a test email",
    "bodyType": "text"
  },
  "accessToken": "<graph-access-token>"
}
```

## Adding a tool

1. Create a file under `tools/<category>/` (e.g. `tools/emails/`).
2. Subclass `BaseTool`, set `name`, `description`, `category`, and implement `execute()`.
3. Decorate it with `@register_tool`.

```python
from tools.base import BaseTool, ToolContext
from tools.registry import register_tool

@register_tool
class MyTool(BaseTool):
    name = "my_tool"
    description = "What this tool does"
    category = "emails"

    async def execute(self, ctx: ToolContext):
        return await ctx.client.get("/me/messages")
```

## Project layout

```text
outlook/
  main.py                FastAPI app and routes
  config.py              Configuration
  api/
    client.py            Microsoft Graph API client
    models.py            Pydantic models
    exceptions.py        Typed errors
  tools/
    base.py              BaseTool abstract class
    registry.py          Decorator-based tool discovery
    emails/ ...          Email tools
```

## License

MIT
