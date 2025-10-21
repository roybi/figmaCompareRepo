#!/usr/bin/env python3
"""
Figma Comparison MCP Server
Can be called directly from Python (no Claude needed)
"""

import asyncio
import base64
from typing import Any
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from server.figma_client import FigmaClient
from server.screenshot import WebScreenshot
from server.comparison import ImageComparison
from server.excel_report import ExcelReporter
from server.auth_manager import AuthManager

app = Server("figma-comparison-server")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="compare_figma_to_url",
            description="Compare Figma design to live URL and generate Excel report",
            inputSchema={
                "type": "object",
                "properties": {
                    "figma_url": {
                        "type": "string",
                        "description": "Figma selection link (Copy link to selection)"
                    },
                    "web_url": {
                        "type": "string",
                        "description": "Live website URL to compare"
                    },
                    "output_filename": {
                        "type": "string",
                        "description": "Optional custom filename for Excel report"
                    },
                    "web_username": {
                        "type": "string",
                        "description": "Optional username for web authentication"
                    },
                    "web_password": {
                        "type": "string",
                        "description": "Optional password for web authentication"
                    },
                    "web_login_url": {
                        "type": "string",
                        "description": "Optional login URL if different from target URL"
                    },
                    "web_cookies": {
                        "type": "object",
                        "description": "Optional cookies as key-value pairs"
                    },
                    "web_headers": {
                        "type": "object",
                        "description": "Optional HTTP headers as key-value pairs"
                    },
                    "figma_token": {
                        "type": "string",
                        "description": "Optional custom Figma token (overrides .env)"
                    },
                    "figma_headers": {
                        "type": "object",
                        "description": "Optional additional Figma API headers"
                    }
                },
                "required": ["figma_url", "web_url"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    """Handle tool calls"""
    
    if name == "compare_figma_to_url":
        figma_url = arguments["figma_url"]
        web_url = arguments["web_url"]
        output_filename = arguments.get("output_filename")
        
        # Extract authentication parameters
        web_username = arguments.get("web_username")
        web_password = arguments.get("web_password")
        web_login_url = arguments.get("web_login_url")
        web_cookies = arguments.get("web_cookies")
        web_headers = arguments.get("web_headers")
        figma_token = arguments.get("figma_token")
        figma_headers = arguments.get("figma_headers")
        
        try:
            # Initialize authentication manager
            auth_manager = AuthManager()
            
            # Get web credentials (with override support)
            web_creds = auth_manager.get_web_credentials(
                override_username=web_username,
                override_password=web_password,
                override_login_url=web_login_url,
                override_cookies=web_cookies,
                override_headers=web_headers
            )
            
            # Get Figma credentials (with override support)
            figma_creds = auth_manager.get_figma_credentials(
                override_token=figma_token,
                override_headers=figma_headers
            )
            
            # Initialize with authentication
            figma = FigmaClient(
                custom_token=figma_creds.get('token'),
                custom_headers=figma_creds.get('headers')
            )
            comparator = ImageComparison()
            reporter = ExcelReporter()
            
            # Parse Figma URL
            file_key, node_id = figma.parse_figma_url(figma_url)
            
            # Get frame info
            frame_info = figma.get_frame_info(file_key, node_id)
            
            # Get screenshots
            figma_image = figma.get_screenshot(file_key, node_id)
            web_image = await WebScreenshot.capture(
                url=web_url,
                width=frame_info['width'],
                height=frame_info['height'],
                username=web_creds.get('username'),
                password=web_creds.get('password'),
                login_url=web_creds.get('login_url'),
                cookies=web_creds.get('cookies'),
                headers=web_creds.get('headers')
            )
            
            # Compare
            differences = comparator.compare(figma_image, web_image)
            
            # Generate report
            for diff in differences:
                reporter.add_comparison(
                    title=diff['title'],
                    description=diff['description'],
                    figma_image_bytes=figma_image,
                    web_image_bytes=web_image
                )
            
            report_path = reporter.save(output_filename)
            
            # Build response
            result = {
                "status": "success",
                "frame_name": frame_info['name'],
                "frame_size": f"{frame_info['width']}x{frame_info['height']}px",
                "web_url": web_url,
                "differences_count": len(differences),
                "differences": [
                    {
                        "title": d['title'],
                        "description": d['description']
                    } for d in differences
                ],
                "report_path": report_path
            }
            
            # Format as text
            response_text = f"""
[OK] Comparison Complete

Frame: {frame_info['name']}
Size: {frame_info['width']}x{frame_info['height']}px
Live URL: {web_url}
Differences Found: {len(differences)}

Differences:
"""
            for i, diff in enumerate(differences, 1):
                response_text += f"\n{i}. {diff['title']}\n   {diff['description']}\n"
            
            response_text += f"\nReport saved: {report_path}"
            
            return [TextContent(type="text", text=response_text)]
            
        except Exception as e:
            error_text = f"[ERROR] Error: {str(e)}"
            return [TextContent(type="text", text=error_text)]
    
    raise ValueError(f"Unknown tool: {name}")

async def run_server():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(read_stream, write_stream, app.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(run_server())