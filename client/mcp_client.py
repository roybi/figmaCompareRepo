"""
Python client to call MCP server directly (no Claude needed)
"""

import asyncio
import subprocess
import json
from typing import Any

class MCPClient:
    """Client to communicate with MCP server"""
    
    def __init__(self, server_script: str):
        self.server_script = server_script
        self.process = None
    
    async def __aenter__(self):
        """Start server process"""
        self.process = await asyncio.create_subprocess_exec(
            'python', self.server_script,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        # Initialize MCP connection
        init_request = {
            "jsonrpc": "2.0",
            "id": 0,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {
                    "tools": {}
                },
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        # Send initialization
        init_json = json.dumps(init_request) + "\n"
        self.process.stdin.write(init_json.encode())
        await self.process.stdin.drain()
        
        # Read initialization response
        init_response_line = await self.process.stdout.readline()
        if init_response_line:
            try:
                init_response = json.loads(init_response_line.decode())
                if "error" in init_response:
                    raise Exception(f"MCP Init Error: {init_response['error']}")
            except json.JSONDecodeError:
                pass  # Some servers might not respond to init properly
        
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Stop server process"""
        if self.process:
            self.process.terminate()
            await self.process.wait()
    
    async def call_tool(self, tool_name: str, arguments: dict) -> Any:
        """Call a tool on the MCP server"""
        
        # Build JSON-RPC request
        request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        # Send request
        request_json = json.dumps(request) + "\n"
        self.process.stdin.write(request_json.encode())
        await self.process.stdin.drain()
        
        # Read response
        response_line = await self.process.stdout.readline()
        
        # Check if we got an empty response
        if not response_line:
            # Try to read stderr to see what went wrong
            stderr = await self.process.stderr.read()
            error_msg = stderr.decode() if stderr else "No stderr output"
            raise Exception(f"Server returned empty response. Server stderr: {error_msg}")
        
        try:
            response = json.loads(response_line.decode())
        except json.JSONDecodeError as e:
            # Read stderr for debugging
            stderr = await self.process.stderr.read()
            error_msg = stderr.decode() if stderr else "No stderr output"
            raise Exception(f"Invalid JSON response: {response_line.decode()!r}. Server stderr: {error_msg}")
        
        if "error" in response:
            raise Exception(f"MCP Error: {response['error']}")
        
        return response.get("result")