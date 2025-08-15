# server.py — Flight Search MCP server (FastMCP 2.x style, Windows-friendly)
# Tools: search_flights, cheapest_route, airport_info
# Resources: file://airports (compat), flight://airports, flight://routes

import json
from pathlib import Path
from typing import Dict, List, Any

from fastmcp import FastMCP  # ✅ use FastMCP package, not mcp.server.fastmcp

# -----------------------------
# Data loading (with safe fallbacks)
# -----------------------------
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"

def load_json(path: Path, fallback: Any):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return fallback

DEFAULT_AIRPORTS = {
    "DHK": { "name": "BGD DHK", "city": "Dhaka", "country": "Bangladesh", "iata": "DHK", "timezone": "Asia/Dhaka" },
    "DAC": { "name": "Hazrat Shahjalal International Airport", "city": "Dhaka", "country": "Bangladesh", "iata": "DAC", "timezone": "Asia/Dhaka" },
    "KTM": { "name": "Tribhuvan International Airport", "city": "Kathmandu", "country": "Nepal", "iata": "KTM", "timezone": "Asia/Kathmandu" },
    "DEL": { "name": "Indira Gandhi International Airport", "city": "Delhi", "country": "India", "iata": "DEL", "timezone": "Asia/Kolkata" },
    "SIN": { "name": "Singapore Changi Airport", "city": "Singapore", "country": "Singapore", "iata": "SIN", "timezone": "Asia/Singapore" },
    "LHR": { "name": "London Heathrow Airport", "city": "London", "country": "UK", "iata": "LHR", "timezone": "Europe/London" },
    "JFK": { "name": "John F. Kennedy International Airport", "city": "New York", "country": "USA", "iata": "JFK", "timezone": "America/New_York" }
}

DEFAULT_FLIGHTS = [
    { "number": "FB101", "origin": "DHK", "destination": "KTM", "price": 120, "currency": "USD" },
    { "number": "FB102", "origin": "DAC", "destination": "KTM", "price": 115, "currency": "USD" },
    { "number": "FB201", "origin": "DAC", "destination": "DEL", "price":  90, "currency": "USD" },
    { "number": "FB202", "origin": "DEL", "destination": "DAC", "price":  95, "currency": "USD" },
    { "number": "FB301", "origin": "SIN", "destination": "DEL", "price": 210, "currency": "USD" }
]

AIRPORTS: Dict[str, Dict] = load_json(DATA_DIR / "airports.json", DEFAULT_AIRPORTS)
FLIGHTS: List[Dict] = load_json(DATA_DIR / "flights.json", DEFAULT_FLIGHTS)

# -----------------------------
# MCP app
# -----------------------------
mcp = FastMCP("Flight Search Server")

# Resources
@mcp.resource("file://airports")  # simple compat view
def resource_airports_basic():
    return {k: {"name": v["name"], "city": v["city"]} for k, v in AIRPORTS.items()}

@mcp.resource("flight://airports")
def resource_airports():
    return AIRPORTS

@mcp.resource("flight://routes")
def resource_routes():
    return FLIGHTS

# Tools
@mcp.tool
def airport_info(code: str) -> dict:
    """Get info for an airport code (e.g., 'DHK', 'DAC', 'KTM')."""
    return AIRPORTS.get(code.strip().upper(), {})

@mcp.tool
def search_flights(origin: str, destination: str) -> List[Dict]:
    """List all flights matching origin -> destination."""
    o, d = origin.strip().upper(), destination.strip().upper()
    return [f for f in FLIGHTS if f["origin"] == o and f["destination"] == d]

@mcp.tool
def cheapest_route(origin: str, destination: str) -> Dict:
    """Return the cheapest flight from origin -> destination, or {} if none."""
    flights = search_flights(origin, destination)
    return min(flights, key=lambda f: f["price"]) if flights else {}

# -----------------------------
# Run (STDIO by default)
# -----------------------------
if __name__ == "__main__":
    # FastMCP's run() defaults to STDIO transport; perfect for Windsurf/Cascade & Inspector
    mcp.run()
