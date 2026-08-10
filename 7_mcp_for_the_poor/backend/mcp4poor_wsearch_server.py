import json
import os

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv(override=True)

CRW_BASE_URL = os.getenv("CRW_BASE_URL", "http://localhost:3000")
CRW_API_KEY = os.getenv("CRW_API_KEY")
CRW_TIMEOUT = float(os.getenv("CRW_TIMEOUT", "60"))

mcp = FastMCP("mcp4poor_wsearch_server")

@mcp.tool()
async def mcp4poor_web_search(query: str) -> str:
    """Search the web with FastCRW and return the raw JSON results.

    Args:
        query: the search terms to look up.
    """
    if not CRW_API_KEY:
        return "Error: CRW_API_KEY is not set."

    async with httpx.AsyncClient(timeout=CRW_TIMEOUT) as client:
        try:
            response = await client.post(
                f"{CRW_BASE_URL}/v1/search",
                headers={
                    "Authorization": f"Bearer {CRW_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={"query": query, "limit": 5},
            )
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            return f"Error: FastCRW returned {e.response.status_code}: {e.response.text}"
        except httpx.HTTPError as e:
            return f"Error: could not reach FastCRW at {CRW_BASE_URL}: {e}"

    return json.dumps(response.json(), indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
