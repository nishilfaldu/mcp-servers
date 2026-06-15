"""
Pydantic models for request/response handling.
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class ToolRequest(BaseModel):
    """Request model for tool execution."""

    tool: str = Field(..., description="Tool name to execute")
    args: Dict[str, Any] = Field(default_factory=dict, description="Tool arguments")
    accessToken: str = Field(..., description="Google Calendar API access token")

    class Config:
        json_schema_extra = {
            "example": {
                "tool": "list_events",
                "args": {"maxResults": 10},
                "accessToken": "your-access-token-here",
            }
        }


class ToolResponse(BaseModel):
    """Response model for tool execution."""

    success: bool = Field(..., description="Whether the operation succeeded")
    result: Optional[Dict[str, Any]] = Field(
        None, description="Tool execution result"
    )
    error: Optional[str] = Field(None, description="Error message if execution failed")

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "result": {
                    "events": [{"id": "...", "summary": "Test Event", "start": "..."}],
                    "total": 1,
                },
                "error": None,
            }
        }
