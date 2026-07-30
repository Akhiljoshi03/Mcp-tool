"""Tool: convert_currency - live FX conversion via the free exchangerate.host API."""

import httpx


def register(mcp) -> str:

    @mcp.tool()
    async def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
        """Convert an amount from one currency to another using live exchange rates."""
        url = "https://api.exchangerate.host/convert"
        params = {"from": from_currency.upper(), "to": to_currency.upper(), "amount": amount}
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
        return {
            "amount": amount,
            "from": from_currency.upper(),
            "to": to_currency.upper(),
            "result": data.get("result"),
        }

    return "convert_currency"
