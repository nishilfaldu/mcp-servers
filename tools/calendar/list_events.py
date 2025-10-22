"""
List events from Google Calendar.
"""

from typing import Any, Dict
from datetime import datetime, timedelta
from ..base import BaseTool, ToolContext
from ..registry import register_tool


@register_tool
class ListEventsTool(BaseTool):
    """List calendar events."""

    name = "list_events"
    description = "List events from Google Calendar with optional time range filtering"
    category = "calendar"

    async def execute(self, ctx: ToolContext) -> Dict[str, Any]:
        """
        List calendar events.

        Args:
            ctx.args.calendarId: Calendar ID (default: "primary")
            ctx.args.maxResults: Maximum number of events (default: 10)
            ctx.args.timeMin: Start time (ISO 8601 format, optional)
            ctx.args.timeMax: End time (ISO 8601 format, optional)
            ctx.args.singleEvents: Expand recurring events (default: true)
            ctx.args.orderBy: Sort order - "startTime" or "updated" (default: "startTime")

        Returns:
            Dictionary with events list and metadata
        """
        calendar_id = ctx.args.get("calendarId", "primary")
        max_results = ctx.args.get("maxResults", 10)
        single_events = ctx.args.get("singleEvents", True)
        order_by = ctx.args.get("orderBy", "startTime")

        # Build query parameters
        params = {
            "maxResults": max_results,
            "singleEvents": single_events,
        }

        # Add time range if specified
        if "timeMin" in ctx.args:
            params["timeMin"] = ctx.args["timeMin"]
        else:
            # Default to now
            params["timeMin"] = datetime.utcnow().isoformat() + "Z"

        if "timeMax" in ctx.args:
            params["timeMax"] = ctx.args["timeMax"]

        # Add ordering if single events
        if single_events:
            params["orderBy"] = order_by

        # Call Calendar API
        response = await ctx.client.get(
            f"/calendars/{calendar_id}/events",
            params=params
        )

        events = response.get("items", [])

        # Format event data
        formatted_events = []
        for event in events:
            # Handle all-day events and timed events
            start = event.get("start", {})
            end = event.get("end", {})

            formatted_events.append({
                "id": event.get("id"),
                "summary": event.get("summary", "(No title)"),
                "description": event.get("description"),
                "location": event.get("location"),
                "start": start.get("dateTime") or start.get("date"),
                "end": end.get("dateTime") or end.get("date"),
                "isAllDay": "date" in start,
                "status": event.get("status"),
                "creator": event.get("creator", {}).get("email"),
                "organizer": event.get("organizer", {}).get("email"),
                "attendees": [
                    {
                        "email": attendee.get("email"),
                        "responseStatus": attendee.get("responseStatus"),
                        "optional": attendee.get("optional", False),
                    }
                    for attendee in event.get("attendees", [])
                ],
                "htmlLink": event.get("htmlLink"),
                "recurringEventId": event.get("recurringEventId"),
            })

        return {
            "events": formatted_events,
            "total": len(formatted_events),
            "calendarId": calendar_id,
        }
