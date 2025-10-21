"""
Microsoft Graph API client for Outlook operations.
"""

import httpx
from typing import Any, Dict, Optional, List
from api.exceptions import OutlookAPIError, AuthenticationError, NotFoundError


class GraphAPIClient:
    """Client for Microsoft Graph API operations."""

    def __init__(self, access_token: str):
        """
        Initialize Graph API client.

        Args:
            access_token: Microsoft Graph API access token
        """
        self.access_token = access_token
        self.base_url = "https://graph.microsoft.com/v1.0"
        self.headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        }

    async def get(
        self, endpoint: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Send GET request to Graph API.

        Args:
            endpoint: API endpoint (e.g., "/me/messages")
            params: Query parameters

        Returns:
            Response JSON data

        Raises:
            OutlookAPIError: On API errors
        """
        url = f"{self.base_url}{endpoint}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(url, headers=self.headers, params=params)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                await self._handle_error(e)
            except Exception as e:
                raise OutlookAPIError(f"Request failed: {str(e)}")

    async def post(
        self, endpoint: str, data: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """
        Send POST request to Graph API.

        Args:
            endpoint: API endpoint
            data: Request body

        Returns:
            Response JSON data, or None if response has no content

        Raises:
            OutlookAPIError: On API errors
        """
        url = f"{self.base_url}{endpoint}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, headers=self.headers, json=data)
                response.raise_for_status()

                # Some endpoints (like sendMail) return 202 with empty body
                if response.status_code == 202 or not response.content:
                    return None

                return response.json()
            except httpx.HTTPStatusError as e:
                await self._handle_error(e)
            except Exception as e:
                raise OutlookAPIError(f"Request failed: {str(e)}")

    async def patch(
        self, endpoint: str, data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Send PATCH request to Graph API.

        Args:
            endpoint: API endpoint
            data: Request body

        Returns:
            Response JSON data

        Raises:
            OutlookAPIError: On API errors
        """
        url = f"{self.base_url}{endpoint}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.patch(url, headers=self.headers, json=data)
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                await self._handle_error(e)
            except Exception as e:
                raise OutlookAPIError(f"Request failed: {str(e)}")

    async def delete(self, endpoint: str) -> None:
        """
        Send DELETE request to Graph API.

        Args:
            endpoint: API endpoint

        Raises:
            OutlookAPIError: On API errors
        """
        url = f"{self.base_url}{endpoint}"

        async with httpx.AsyncClient() as client:
            try:
                response = await client.delete(url, headers=self.headers)
                response.raise_for_status()
            except httpx.HTTPStatusError as e:
                await self._handle_error(e)
            except Exception as e:
                raise OutlookAPIError(f"Request failed: {str(e)}")

    async def _handle_error(self, error: httpx.HTTPStatusError) -> None:
        """
        Handle HTTP errors from Graph API.

        Args:
            error: HTTP error from httpx

        Raises:
            Appropriate OutlookAPIError subclass
        """
        status_code = error.response.status_code

        try:
            error_data = error.response.json()
            message = error_data.get("error", {}).get("message", str(error))
        except:
            message = str(error)

        if status_code == 401:
            raise AuthenticationError(message)
        elif status_code == 404:
            raise NotFoundError(message)
        else:
            raise OutlookAPIError(message, status_code=status_code)
