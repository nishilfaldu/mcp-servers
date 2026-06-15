# Google Calendar MCP Server

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)

A FastAPI server that exposes Google Calendar as LLM-callable tools, following the
same tool/registry pattern as the other servers in this repo (see the
[repo README](../README.md)). It takes a Google access token per request and
handles event CRUD against the Calendar API.

## Tools

| Tool | What it does |
|------|--------------|
| `list_events` | List events with time-range filtering |
| `get_event` | Get a single event in detail |
| `create_event` | Create a new event |
| `update_event` | Update an existing event |
| `delete_event` | Delete an event |
| `list_calendars` | List the user's available calendars |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your Google OAuth client ID/secret
```

### Google Cloud setup

1. In the [Google Cloud Console](https://console.cloud.google.com/), create a
   project and enable the **Google Calendar API**.
2. Create OAuth 2.0 credentials (Web application).
3. Request these scopes:
   - `https://www.googleapis.com/auth/calendar`
   - `https://www.googleapis.com/auth/calendar.events`
   - `https://www.googleapis.com/auth/userinfo.email`
   - `https://www.googleapis.com/auth/userinfo.profile`
4. Put the client ID and secret in `.env`.

## Running

```bash
python main.py    # http://localhost:8000
```

## API

| Endpoint | Purpose |
|----------|---------|
| `GET /tools/list` | List all registered tools |
| `POST /tools/call` | Execute a tool |

The Google access token is supplied per call, so the server holds no credentials:

```json
POST /tools/call
{
  "tool": "create_event",
  "args": {
    "summary": "Team Meeting",
    "start": { "dateTime": "2025-01-15T10:00:00-08:00", "timeZone": "America/Los_Angeles" },
    "end":   { "dateTime": "2025-01-15T11:00:00-08:00", "timeZone": "America/Los_Angeles" },
    "attendees": ["colleague@example.com"]
  },
  "accessToken": "<google-access-token>"
}
```

## Using it with Convex (optional)

This server was originally built to back an AI companion agent on a
[Convex](https://www.convex.dev/) backend, which is why tools take an
`accessToken` per request instead of managing OAuth themselves. The division of
responsibilities was:

- **Convex** owns the OAuth flow — it stores Google tokens, refreshes them, and
  ties them to a user session.
- **This server** stays stateless — Convex passes a valid access token along with
  each `/tools/call`, and the server just talks to the Calendar API.

A thin bridge on the Convex side fetches a fresh token and forwards the call:

```typescript
// Convex action: get a valid token, then call this MCP server
const credentials = await getGoogleCredentials(ctx, userId); // refreshes if expired
await fetch(`${GOOGLE_MCP_URL}/tools/call`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ tool: "list_events", args, accessToken: credentials.accessToken }),
});
```

Any host that can perform Google OAuth and forward an access token works the same
way — Convex is just the one this was wired into.

## Project layout

```text
google-calendar/
  main.py                FastAPI app and routes
  config.py              Configuration
  api/
    client.py            Google Calendar API client
    models.py            Pydantic models
    exceptions.py        Typed errors
  tools/
    base.py              BaseTool abstract class
    registry.py          Decorator-based tool discovery
    calendar/ ...        Calendar tools
```

## License

MIT
