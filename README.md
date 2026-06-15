# MCP Servers

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![Model Context Protocol](https://img.shields.io/badge/Model%20Context%20Protocol-000000?style=flat-square)](https://modelcontextprotocol.io/)

> A small fleet of tool servers I built while learning how to wire external APIs
> into an LLM agent. They started as one server for a product I was working on
> (an AI companion on a Convex backend), then turned into a reusable pattern I
> applied to a few more integrations.

Each server takes a third-party API — Canvas LMS, Google Calendar, Microsoft
Outlook — and exposes it as a set of discrete, LLM-callable tools behind a small
FastAPI HTTP layer. The interesting part isn't any single integration; it's that
all three share the same skeleton, so adding a new tool (or a whole new service)
is mostly filling in one class.

## The servers

| Server | What it wraps | Tools | Notes |
|--------|---------------|:-----:|-------|
| [`canvas/`](./canvas) | Canvas LMS REST API | 18 | The most complete one; where the pattern started |
| [`google-calendar/`](./google-calendar) | Google Calendar API | 6 | Built to back an AI companion agent on Convex |
| [`outlook/`](./outlook) | Microsoft Outlook (Graph API) | 10 | Email read/send/search/organize |

Each folder is self-contained — its own `requirements.txt`, `main.py`, and
README with setup details specific to that API.

## The shared pattern

Every server is the same four moving parts:

```text
        ┌──────────────────────────────────────────────────────┐
        │  FastAPI app (main.py)                                 │
        │   GET  /tools(/list)   → advertise available tools     │
        │   POST /tools/call     → run one tool                  │
        └───────────────────────┬──────────────────────────────┘
                                │ tool name + args (+ per-request token)
                                ▼
        ┌──────────────────────────────────────────────────────┐
        │  Tool registry (tools/registry.py)                     │
        │   @register_tool auto-discovers every BaseTool         │
        └───────────────────────┬──────────────────────────────┘
                                │ resolves name → tool instance
                                ▼
        ┌───────────────────────────┐      ┌────────────────────┐
        │  BaseTool (tools/base.py)  │─────▶│  API client         │
        │   name, description,       │      │  (api/client.py)    │
        │   category, execute()      │      │  httpx + auth       │
        └───────────────────────────┘      └─────────┬──────────┘
                                                      ▼
                                            third-party API
                                       (Canvas / Google / Graph)
```

- **`api/client.py`** — a thin async (`httpx`) client for the upstream API plus
  typed errors in `api/exceptions.py`.
- **`api/models.py`** — Pydantic models for request/response validation.
- **`tools/base.py`** — a `BaseTool` abstract class. Each tool declares a `name`,
  `description`, and `category`, and implements `execute()`.
- **`tools/registry.py`** — a `@register_tool` decorator that auto-discovers tools
  on import, so the HTTP layer never hardcodes a tool list.

Credentials are passed **per request** rather than stored, which keeps each
server stateless and lets the calling application own auth and token refresh.

## Adding a new tool

```python
from tools.base import BaseTool, ToolContext
from tools.registry import register_tool

@register_tool
class MyTool(BaseTool):
    name = "my_tool"
    description = "What this tool does"
    category = "courses"

    async def execute(self, ctx: ToolContext) -> dict:
        data = await ctx.client.get("/some/endpoint")
        return {"data": data}
```

Drop the file under the right `tools/<category>/` folder and the registry picks
it up — no wiring required.

## What I took away from this

- A registry + base-class pattern makes "expose an API to an LLM" mostly
  mechanical, and keeps tools small and independently testable.
- Returning rich structured JSON beats pre-formatting text for the model — give
  it the data and let it decide what's relevant.
- Keeping auth out of the server (tokens per request) made the same code reusable
  across very different OAuth setups (Canvas tokens, Google OAuth, Azure AD).

## License

MIT.
