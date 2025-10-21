#!/usr/bin/env python3
"""
Figma Comparison Tool - Uses MCP server internally
No Claude needed!
"""

import asyncio
from client.mcp_client import MCPClient

async def main():
    print("=" * 60)
    print("FIGMA COMPARISON TOOL")
    print("Using MCP Server Architecture")
    print("=" * 60)
    print()
    
    # Get input
    figma_url = input("Figma link (Copy link to selection): ").strip()
    web_url = input("Live page URL: ").strip()
    print()
    
    print("-" * 60)
    print("Starting comparison via MCP server...")
    print("-" * 60)
    print()
    
    # Use MCP server
    async with MCPClient("server/mcp_server.py") as client:
        try:
            # Call the comparison tool
            result = await client.call_tool(
                "compare_figma_to_url",
                {
                    "figma_url": figma_url,
                    "web_url": web_url
                }
            )
            
            # Display results
            if result and "content" in result:
                for content in result["content"]:
                    if content.get("type") == "text":
                        print(content["text"])
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main())