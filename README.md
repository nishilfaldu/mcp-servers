# Outlook MCP Worker

HTTP API server for managing Microsoft Outlook emails via the Microsoft Graph API.

## Features

### Email Management Tools
- **list_emails** - List emails from a specific folder (inbox, sent, drafts, etc.)
- **send_email** - Send new emails with support for CC, BCC, and HTML
- **reply_email** - Reply to existing emails (reply or reply all)
- **search_emails** - Search emails by keywords, sender, attachments, etc.
- **delete_email** - Delete emails (moves to deleted items)
- **get_email** - Get full email details including body and attachments
- **empty_inbox** - Delete all emails from inbox (with optional read-only filter)
- **mark_read** - Mark emails as read or unread
- **move_email** - Move emails between folders
- **list_folders** - List all mail folders

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp env.template .env
# Edit .env with your Microsoft Graph API credentials
```

## Configuration

### Microsoft Graph API Setup

1. Register an application in Azure AD:
   - Go to https://portal.azure.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade
   - Click "New registration"
   - Name your app and select account types
   - Add redirect URI if using OAuth flow

2. Configure API permissions:
   - Go to "API permissions"
   - Add the following Microsoft Graph permissions:
     - Mail.Read
     - Mail.ReadWrite
     - Mail.Send
     - MailboxSettings.Read

3. Generate credentials:
   - For development: Use the Graph Explorer to get an access token
   - For production: Implement OAuth 2.0 flow with client ID and secret

4. Add your access token to `.env`:
```
MICROSOFT_GRAPH_ACCESS_TOKEN=your_access_token_here
```

## Running the Server

Start the development server:
```bash
python main.py
```

Or use uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at `http://localhost:8000`

## API Usage

### List Available Tools
```bash
GET http://localhost:8000/tools/list
```

Response:
```json
{
  "tools": [
    {
      "name": "list_emails",
      "description": "List emails from a specific folder",
      "category": "emails"
    },
    ...
  ],
  "total": 10,
  "categories": ["emails"]
}
```

### Call a Tool
```bash
POST http://localhost:8000/tools/call
Content-Type: application/json

{
  "tool": "list_emails",
  "args": {
    "folder": "inbox",
    "maxResults": 10,
    "unreadOnly": true
  },
  "accessToken": "your_access_token"
}
```

Response:
```json
{
  "success": true,
  "result": {
    "emails": [
      {
        "id": "...",
        "subject": "Meeting reminder",
        "from": "sender@example.com",
        "fromName": "John Doe",
        "receivedAt": "2025-01-15T10:30:00Z",
        "isRead": false,
        "hasAttachments": false,
        "preview": "Don't forget about our meeting..."
      }
    ],
    "total": 10,
    "folder": "inbox"
  }
}
```

## Tool Examples

### Send Email
```json
{
  "tool": "send_email",
  "args": {
    "to": "recipient@example.com",
    "subject": "Hello from Outlook MCP",
    "body": "This is a test email",
    "bodyType": "text",
    "importance": "normal"
  },
  "accessToken": "your_access_token"
}
```

### Search Emails
```json
{
  "tool": "search_emails",
  "args": {
    "query": "meeting",
    "from": "boss@example.com",
    "hasAttachments": true,
    "maxResults": 20
  },
  "accessToken": "your_access_token"
}
```

### Reply to Email
```json
{
  "tool": "reply_email",
  "args": {
    "messageId": "AAMkAGI2...",
    "body": "Thanks for your email!",
    "replyAll": false
  },
  "accessToken": "your_access_token"
}
```

### Get Email Details
```json
{
  "tool": "get_email",
  "args": {
    "messageId": "AAMkAGI2...",
    "includeAttachments": true
  },
  "accessToken": "your_access_token"
}
```

### Mark as Read
```json
{
  "tool": "mark_read",
  "args": {
    "messageId": "AAMkAGI2...",
    "isRead": true
  },
  "accessToken": "your_access_token"
}
```

### Move Email
```json
{
  "tool": "move_email",
  "args": {
    "messageId": "AAMkAGI2...",
    "destinationFolder": "archive"
  },
  "accessToken": "your_access_token"
}
```

### Empty Inbox
```json
{
  "tool": "empty_inbox",
  "args": {
    "onlyRead": true
  },
  "accessToken": "your_access_token"
}
```

## Architecture

This project follows the same architecture as the Canvas MCP Worker:

- **FastAPI** - Modern async web framework
- **Tool Registry** - Automatic tool discovery and registration
- **BaseTool** - Abstract base class for all tools
- **Microsoft Graph API Client** - HTTP client for Graph API operations
- **Pydantic Models** - Request/response validation

### Project Structure
```
outlook-mcp-worker/
├── main.py                 # FastAPI app and routes
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── api/
│   ├── client.py         # Microsoft Graph API client
│   ├── models.py         # Pydantic request/response models
│   └── exceptions.py     # Custom exception classes
├── tools/
│   ├── base.py           # BaseTool abstract class
│   ├── registry.py       # Tool registration system
│   └── emails/           # Email management tools
│       ├── list_emails.py
│       ├── send_email.py
│       ├── reply_email.py
│       ├── search_emails.py
│       ├── delete_email.py
│       ├── get_email.py
│       ├── empty_inbox.py
│       ├── mark_read.py
│       ├── move_email.py
│       └── list_folders.py
└── tests/                # Unit tests
```

## Error Handling

The API returns structured error responses:

```json
{
  "success": false,
  "error": "Tool not found: invalid_tool"
}
```

HTTP Status Codes:
- `200` - Success
- `400` - Validation error (invalid arguments)
- `401` - Authentication error (invalid access token)
- `404` - Not found (tool or resource)
- `500` - Internal server error

## Development

### Adding New Tools

1. Create a new file in `tools/emails/` (or a new category folder)
2. Inherit from `BaseTool` and implement `execute()`
3. Use the `@register_tool` decorator
4. Import the tool in `main.py`

Example:
```python
from tools.base import BaseTool, ToolContext
from tools.registry import register_tool

@register_tool
class MyNewTool(BaseTool):
    name = "my_new_tool"
    description = "Does something useful"
    category = "emails"

    async def execute(self, ctx: ToolContext):
        # Your tool logic here
        result = await ctx.client.get("/me/messages")
        return {"data": result}
```

### Running Tests
```bash
pytest tests/
```

## License

MIT

## Contributing

Contributions welcome! Please open an issue or PR.
