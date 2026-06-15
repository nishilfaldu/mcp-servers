# Canvas MCP Server

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)

A FastAPI server that exposes the [Canvas LMS](https://www.instructure.com/canvas)
REST API as a set of LLM-callable tools. It returns comprehensive structured JSON
(40+ fields per course) rather than pre-formatted text, so a model has the full
context to answer questions about courses, assignments, quizzes, and discussions.

This is the most built-out of the three servers in this repo — it's where the
shared tool/registry pattern (see the [repo README](../README.md)) started.

## Tools

| Category | Tool | What it returns |
|----------|------|-----------------|
| **Courses** | `list_courses` | All of a user's courses, each with 40+ fields |
| | `get_course` | A single course in full detail |
| | `get_course_progress` | Module/requirement completion for a course |
| | `get_course_users` | Users (classmates, teachers) in a course |
| | `preview_html` | Render Canvas-flavored HTML with course context |
| **Assignments** | `list_assignments` | Assignments for a course |
| | `get_assignment` | A single assignment in detail |
| | `get_assignment_submission` | A submission, with score and feedback |
| **Quizzes** | `list_quizzes` | Quizzes for a course |
| | `get_quiz` | A single quiz |
| | `list_quiz_submissions` | Submissions for a quiz |
| | `get_quiz_submission` | A single quiz submission |
| **Discussions** | `list_discussion_topics` | Discussion topics for a course |
| | `get_discussion_topic` | A single topic |
| | `list_discussion_entries` | Entries within a topic |
| | `list_entry_replies` | Replies to a discussion entry |
| **Announcements** | `list_announcements` | Announcements for a course |
| **Enrollments** | `list_enrollments` | Enrollments for a course |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your Canvas API token and URL
```

Canvas credentials can be passed per request (see below) or set in `.env` for
local development. A token is generated under Canvas → Account → Settings →
*New Access Token*.

## Running

```bash
uvicorn main:app --reload    # http://localhost:8000
```

## API

| Endpoint | Purpose |
|----------|---------|
| `GET /tools` | List all registered tools with metadata |
| `POST /tools/call` | Execute a tool |
| `GET /health` | Health check |

Tokens are passed per request, so the server stays stateless:

```json
POST /tools/call
{
  "tool": "list_courses",
  "args": { "enrollmentState": "active", "perPage": 100 },
  "canvasApiUrl": "https://canvas.example.edu",
  "canvasApiToken": "your-api-token"
}
```

A successful response wraps the Canvas payload:

```json
{
  "result": {
    "courses": [
      {
        "id": 12345,
        "name": "Introduction to Psychology",
        "course_code": "PSY 101",
        "enrollments": [
          { "computed_current_score": 87.5, "computed_current_grade": "B+" }
        ]
      }
    ],
    "total": 5
  },
  "error": null
}
```

## Adding a tool

1. Create a file under `tools/<category>/`.
2. Subclass `BaseTool`, set `name`, `description`, `category`, and implement `execute()`.
3. Decorate it with `@register_tool` — discovery and routing are automatic.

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

## Project layout

```text
canvas/
  main.py                FastAPI app and routes
  config.py              Configuration
  api/
    client.py            Canvas API HTTP client (httpx)
    models.py            Pydantic models
    exceptions.py        Typed Canvas API errors
  tools/
    base.py              BaseTool abstract class
    registry.py          Decorator-based tool discovery
    courses/ ...         Tools grouped by category
  utils/
    canvas_params.py     Builders for Canvas `include[]` query params
```

## License

MIT (see `LICENSE`).
