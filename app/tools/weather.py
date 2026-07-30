"""Tool: get_weather - current weather for a lat/lon via the free Open-Meteo API."""

import httpx


def register(mcp) -> str:

    @mcp.tool()
    async def get_weather(latitude: float, longitude: float) -> dict:
        """Get current weather (temperature, windspeed, conditions) for a location."""
        url = "https://api.open-meteo.com/v1/forecast"
        params = {"latitude": latitude, "longitude": longitude, "current_weather": True}
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        return data.get("current_weather", {})

    return "get_weather"
