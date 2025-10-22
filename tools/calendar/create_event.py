"""
Create a new event in Google Calendar.
"""

from typing import Any, Dict
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class CreateEventTool(BaseTool):
    """Create a new calendar event."""

    name = "create_event"
    description = "Create a new event in Google Calendar"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        Create a calendar event.

        Args:
            ctx.args.calendarId: Calendar ID (default: "primary")
            ctx.args.summary: Event title (required)
            ctx.args.description: Event description (optional)
            ctx.args.location: Event location (optional)
            ctx.args.start: Start time - dict with "dateTime" or "date" (required)
            ctx.args.end: End time - dict with "dateTime" or "date" (required)
            ctx.args.attendees: List of attendee emails (optional)
            ctx.args.reminders: Reminder settings (optional)
            ctx.args.timeZone: Time zone (optional, default: UTC)

        Returns:
            Created event data
        """
        calendar_id = ctx.args.get("calendarId", "primary")

        # Build event object
        event = {
            "summary": ctx.args["summary"],
            "start": ctx.args["start"],
            "end": ctx.args["end"],
        }

        # Add optional fields
        if "description" in ctx.args:
            event["description"] = ctx.args["description"]

        if "location" in ctx.args:
            event["location"] = ctx.args["location"]

        if "attendees" in ctx.args:
            event["attendees"] = [
                {"email": email} for email in ctx.args["attendees"]
            ]

        if "reminders" in ctx.args:
            event["reminders"] = ctx.args["reminders"]
        else:
            # Default reminders
            event["reminders"] = {
                "useDefault": True
            }

        # Add timezone to start/end if provided
        if "timeZone" in ctx.args:
            if "dateTime" in event["start"]:
                event["start"]["timeZone"] = ctx.args["timeZone"]
            if "dateTime" in event["end"]:
                event["end"]["timeZone"] = ctx.args["timeZone"]

        # Create the event
        response = await ctx.client.post(
            f"/calendars/{calendar_id}/events",
            data=event
        )

        return {
            "success": True,
            "event": {
                "id": response.get("id"),
                "summary": response.get("summary"),
                "start": response.get("start"),
                "end": response.get("end"),
                "htmlLink": response.get("htmlLink"),
            }
        }

    def validate_args(self, args: Dict[str, Any]) -> None:
        """Validate required arguments."""
        if "summary" not in args:
            raise ValueError("'summary' is required")
        if "start" not in args:
            raise ValueError("'start' is required")
        if "end" not in args:
            raise ValueError("'end' is required")
