#!/usr/bin/env python3
"""Test MCP server with authentication support"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from client.mcp_client import MCPClient

async def test_server_with_auth():
    print("="*60)
    print("MCP SERVER AUTHENTICATION TEST")
    print("="*60)
    print()
    
    # Get URLs
    figma_url = input("Figma URL (or press Enter to skip): ").strip()
    web_url = input("Web URL (or press Enter to skip): ").strip()
    
    if not figma_url or not web_url:
        print("\nUsing test URLs...")
        figma_url = "https://www.figma.com/design/td0qlRpXOxlmwvcDa4syQm/MEDITIK-2025?node-id=5212-25495&m=dev"
        web_url = "https://torim.test.prat.idf.il/make-appointment/choose-filters?endDate=2025-11-16&facilityId=10842&serviceTypeId=1079&startDate=2025-10-30&timeOfDay=3"
    
    # Get authentication details
    print("\n" + "-"*60)
    print("AUTHENTICATION OPTIONS")
    print("-"*60)
    
    # Web authentication
    web_username = input("Web username (optional): ").strip() or None
    web_password = input("Web password (optional): ").strip() or None
    web_login_url = input("Login URL if different (optional): ").strip() or None
    
    # Figma authentication  
    figma_token = input("Custom Figma token (optional): ").strip() or None
    
    print("\nStarting MCP server test with authentication...")
    print("-"*60)
    
    try:
        async with MCPClient("server/mcp_server.py") as client:
            print("\n[OK] Client connected to server")
            print("\nCalling comparison tool with authentication...")
            
            # Build arguments
            args = {
                "figma_url": figma_url,
                "web_url": web_url
            }
            
            # Add authentication parameters if provided
            if web_username:
                args["web_username"] = web_username
            if web_password:
                args["web_password"] = web_password
            if web_login_url:
                args["web_login_url"] = web_login_url
            if figma_token:
                args["figma_token"] = figma_token
            
            result = await client.call_tool("compare_figma_to_url", args)
            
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

def test_without_input():
    """Test with predefined credentials - modify as needed"""
    async def run_test():
        figma_url = "https://www.figma.com/design/td0qlRpXOxlmwvcDa4syQm/MEDITIK-2025?node-id=5212-25495&m=dev"
        web_url = "https://torim.test.prat.idf.il/make-appointment/choose-filters?endDate=2025-11-16&facilityId=10842&serviceTypeId=1079&startDate=2025-10-30&timeOfDay=3"
        
        # Example with authentication (modify credentials as needed)
        args = {
            "figma_url": figma_url,
            "web_url": web_url,
            # Uncomment and modify these as needed:
            # "web_username": "your_username",
            # "web_password": "your_password",
            # "web_login_url": "https://torim.test.prat.idf.il/login",
            # "figma_token": "your_custom_figma_token"
        }
        
        async with MCPClient("server/mcp_server.py") as client:
            result = await client.call_tool("compare_figma_to_url", args)
            try:
                print(f"Result: {result}")
            except UnicodeEncodeError:
                # Convert to ASCII-safe representation
                result_str = str(result).encode('ascii', 'replace').decode('ascii')
                print(f"Result: {result_str}")
    
    asyncio.run(run_test())

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        test_without_input()
        
    else:
        asyncio.run(test_server_with_auth())