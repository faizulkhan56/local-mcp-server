# server_mcp.py — Flight Search MCP server (official MCP SDK: mcp.server.fastmcp)

import json, asyncio
from pathlib import Path
from typing import Dict, List, Any

from mcp.server.fastmcp import FastMCP
from mcp.server.stdio import stdio_server  # async context manager in recent versions

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

def load_json(p: Path, fallback: Any):
    try:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        pass
    return fallback

AIRPORTS: Dict[str, Dict] = load_json(DATA / "airports.json", {
    "DHK": { "name": "BGD DHK", "city": "Dhaka", "country": "Bangladesh", "iata": "DHK", "timezone": "Asia/Dhaka" },
    "DAC": { "name": "Hazrat Shahjalal International Airport", "city": "Dhaka", "country": "Bangladesh", "iata": "DAC", "timezone": "Asia/Dhaka" },
    "KTM": { "name": "Tribhuvan International Airport", "city": "Kathmandu", "country": "Nepal", "iata": "KTM", "timezone": "Asia/Kathmandu" },
})
FLIGHTS: List[Dict] = load_json(DATA / "flights.json", [
    { "number": "FB101", "origin": "DHK", "destination": "KTM", "price": 120, "currency": "USD" },
    { "number": "FB102", "origin": "DAC", "destination": "KTM", "price": 115, "currency": "USD" },
])

# IMPORTANT: name it 'mcp' (Inspector looks for mcp/server/app)
mcp = FastMCP("Flight Search Server (official SDK)")

# Resources
@mcp.resource("flight://airports")
def res_airports():
    return AIRPORTS

@mcp.resource("flight://routes")
def res_routes():
    return FLIGHTS

# Tools
@mcp.tool()
def airport_info(code: str) -> dict:
    return AIRPORTS.get(code.strip().upper(), {})

@mcp.tool()
def search_flights(origin: str, destination: str) -> List[Dict]:
    o, d = origin.strip().upper(), destination.strip().upper()
    return [f for f in FLIGHTS if f["origin"] == o and f["destination"] == d]

@mcp.tool()
def cheapest_route(origin: str, destination: str) -> Dict:
    flights = search_flights(origin, destination)
    return min(flights, key=lambda f: f["price"]) if flights else {}

async def main():
    # recent mcp: stdio_server is an async context manager yielding (read, write)
    async with stdio_server() as (read, write):
        await mcp.serve(read, write)

if __name__ == "__main__":
    asyncio.run(main())
