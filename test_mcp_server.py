#!/usr/bin/env python3
"""Test if MCP server works"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from client.mcp_client import MCPClient

async def test_server():
    print("="*60)
    print("MCP SERVER TEST")
    print("="*60)
    print()
    
    # Test URLs (replace with your own)
    figma_url = input("Figma URL (or press Enter to skip): ").strip()
    web_url = input("Web URL (or press Enter to skip): ").strip()
    
    if not figma_url or not web_url:
        print("\nUsing test URLs (these will fail, but we can see if server starts)")
        figma_url = "https://www.figma.com/file/test/test?node-id=1:1"
        web_url = "https://example.com"
    
    print("\nStarting MCP server test...")
    print("-"*60)
    
    try:
        async with MCPClient("server/mcp_server.py") as client:
            print("\n[OK] Client connected to server")
            print("\nCalling comparison tool...")
            
            result = await client.call_tool(
                "compare_figma_to_url",
                {
                    "figma_url": figma_url,
                    "web_url": web_url
                }
            )
            
            print("\n" + "="*60)
            print("SUCCESS!")
            print("="*60)
            print("\nResult:")
            
            # Handle Unicode characters that Windows console can't display
            try:
                print(result)
            except UnicodeEncodeError:
                # Convert to ASCII-safe representation
                result_str = str(result).encode('ascii', 'replace').decode('ascii')
                print(result_str)
            
    except Exception as e:
        print("\n" + "="*60)
        print("ERROR OCCURRED")
        print("="*60)
        print(f"\n{type(e).__name__}: {str(e)}")
        import traceback
        print("\nFull traceback:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_server())