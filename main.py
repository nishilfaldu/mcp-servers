"""
Outlook MCP HTTP API Server.

This server provides tools for interacting with Microsoft Outlook via the Graph API.
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from config import Config
from api.models import ToolRequest, ToolResponse
from api.exceptions import OutlookAPIError, AuthenticationError, NotFoundError, ValidationError
from tools.base import ToolContext
from tools.registry import registry

# Import all tools to trigger registration
from tools.emails import (
    ListEmailsTool,
    SendEmailTool,
    ReplyEmailTool,
    SearchEmailsTool,
    DeleteEmailTool,
    GetEmailTool,
    EmptyInboxTool,
    MarkReadTool,
    MoveEmailTool,
    ListFoldersTool,
)

# Create FastAPI app
app = FastAPI(
    title=Config.API_TITLE,
    version=Config.API_VERSION,
    description="HTTP API for Outlook MCP tools using Microsoft Graph API",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint - API information."""
    return {
        "name": Config.API_TITLE,
        "version": Config.API_VERSION,
        "description": "Outlook MCP HTTP API Server",
        "endpoints": {
            "/tools/list": "List all available tools",
            "/tools/call": "Call a specific tool",
        },
    }


@app.get("/tools/list")
async def list_tools():
    """List all available tools."""
    tools = registry.list_all()
    return {
        "tools": [
            {
                "name": tool.name,
                "description": tool.description,
                "category": tool.category,
            }
            for tool in tools
        ],
        "total": len(tools),
        "categories": registry.get_categories(),
    }


@app.post("/tools/call")
async def call_tool(request: ToolRequest) -> ToolResponse:
    """
    Call a specific tool.

    Args:
        request: ToolRequest with tool name, args, and access token

    Returns:
        ToolResponse with result or error

    Raises:
        HTTPException: On errors
    """
    try:
        # Get the tool
        tool = registry.get(request.tool)

        # Create context
        ctx = ToolContext(
            access_token=request.accessToken,
            args=request.args,
        )

        # Execute the tool
        result = await tool.run(ctx)

        # Return success response
        return ToolResponse(
            success=True,
            result=result,
        )

    except KeyError as e:
        # Tool not found
        raise HTTPException(
            status_code=404,
            detail=f"Tool not found: {str(e)}",
        )

    except ValidationError as e:
        # Validation error
        raise HTTPException(
            status_code=400,
            detail=f"Validation error: {str(e)}",
        )

    except AuthenticationError as e:
        # Authentication error
        raise HTTPException(
            status_code=401,
            detail=f"Authentication error: {str(e)}",
        )

    except NotFoundError as e:
        # Resource not found
        raise HTTPException(
            status_code=404,
            detail=f"Resource not found: {str(e)}",
        )

    except OutlookAPIError as e:
        # Outlook API error
        raise HTTPException(
            status_code=e.status_code or 500,
            detail=f"Outlook API error: {str(e)}",
        )

    except Exception as e:
        # Unknown error
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}",
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
        },
    )


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
