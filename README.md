# Google Calendar MCP Server

MCP (Model Context Protocol) server for Google Calendar integration.

## Features

### Google Calendar Tools
- ✅ `list_events` - List calendar events with time range filtering
- ✅ `create_event` - Create new calendar events
- ✅ `update_event` - Update existing events
- ✅ `delete_event` - Delete events
- ✅ `get_event` - Get detailed event information
- ✅ `list_calendars` - List available calendars

### Planned
- Gmail integration (list, send, search emails)
- Google Drive integration (list, upload, download files)

## Setup

### Prerequisites
- Python 3.11+
- Google Cloud Project with Calendar API enabled
- OAuth 2.0 credentials

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your credentials
```

### Google Cloud Console Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **Google Calendar API**
4. Create OAuth 2.0 credentials (Web application)
5. Add authorized redirect URI:
   - `https://your-convex-deployment.convex.site/oauth/google/callback`
6. Add required scopes:
   - `https://www.googleapis.com/auth/calendar`
   - `https://www.googleapis.com/auth/calendar.events`
   - `https://www.googleapis.com/auth/userinfo.email`
   - `https://www.googleapis.com/auth/userinfo.profile`
7. Copy Client ID and Client Secret to `.env`

## Running the Server

### Development
```bash
python main.py
```

Server will start at `http://localhost:8000`

### Production (Vercel)
```bash
vercel
```

## API Endpoints

### `GET /`
API information and available endpoints

### `GET /tools/list`
List all available tools with descriptions

### `POST /tools/call`
Execute a tool

**Request Body:**
```json
{
  "tool": "list_events",
  "args": {
    "maxResults": 10,
    "timeMin": "2025-01-01T00:00:00Z"
  },
  "accessToken": "your-google-access-token"
}
```

**Response:**
```json
{
  "success": true,
  "result": {
    "events": [...],
    "total": 10
  }
}
```

## Tool Examples

### List Events
```json
{
  "tool": "list_events",
  "args": {
    "calendarId": "primary",
    "maxResults": 10,
    "timeMin": "2025-01-01T00:00:00Z"
  },
  "accessToken": "..."
}
```

### Create Event
```json
{
  "tool": "create_event",
  "args": {
    "summary": "Team Meeting",
    "description": "Weekly sync",
    "start": {
      "dateTime": "2025-01-15T10:00:00-08:00",
      "timeZone": "America/Los_Angeles"
    },
    "end": {
      "dateTime": "2025-01-15T11:00:00-08:00",
      "timeZone": "America/Los_Angeles"
    },
    "attendees": ["colleague@example.com"]
  },
  "accessToken": "..."
}
```

### Update Event
```json
{
  "tool": "update_event",
  "args": {
    "eventId": "event-id-here",
    "summary": "Updated Meeting Title",
    "location": "Conference Room B"
  },
  "accessToken": "..."
}
```

### Delete Event
```json
{
  "tool": "delete_event",
  "args": {
    "eventId": "event-id-here"
  },
  "accessToken": "..."
}
```

## Integration with Convex

This server is designed to work with Convex for OAuth token management. The Convex backend handles:
- OAuth flow and token storage
- Token refresh
- User session management

## Architecture

```
google-mcp-server/
├── api/
│   ├── __init__.py
│   ├── client.py         # Google Calendar API client
│   ├── exceptions.py     # Custom exceptions
│   └── models.py         # Pydantic models
├── tools/
│   ├── __init__.py
│   ├── base.py           # BaseTool class
│   ├── registry.py       # Tool registry
│   └── calendar/         # Calendar tools
│       ├── list_events.py
│       ├── create_event.py
│       ├── update_event.py
│       ├── delete_event.py
│       ├── get_event.py
│       └── list_calendars.py
├── config.py             # Configuration
├── main.py               # FastAPI server
└── requirements.txt
```

## License

MIT
