#!/usr/bin/env python3
"""
MCP Client Script

A command-line tool to interact with MCP (Model Context Protocol) servers.
Supports multiple commands, prompts, and output to files.

Usage:
    python mcp_client.py --server Challenge_1 --command "get_user_info" --prompt "Get info for user john" --output results.txt
    python mcp_client.py --server Challenge_1 --command "cmd1" --command "cmd2" --prompt "Execute multiple commands"
"""

import argparse
import asyncio
import json
import sys
import uuid
from typing import List, Dict, Any, Optional, Tuple
from contextlib import AsyncExitStack
import logging

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.sse import sse_client
import aiohttp

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MCPClient:
    """Client for interacting with MCP servers using the official MCP SDK"""
    
    def __init__(self, server_config: Dict[str, Any]):
        """
        Initialize MCP client with server configuration
        
        Args:
            server_config: Dictionary containing server connection details
                - For named servers: {"name": "Challenge_1"}
                - For direct command: {"command": "python", "args": ["server.py"]}
                - For direct URL: {"url": "http://localhost:9001/sse"}
        """
        self.server_config = server_config
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()
        self.transport_type = None
    
    async def __aenter__(self):
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.cleanup()
    
    async def connect(self):
        """Connect to the MCP server"""
        try:
            # Determine connection type and establish transport
            if "url" in self.server_config:
                # Handle direct URL connections (HTTP/SSE)
                await self._connect_sse(self.server_config["url"])
            elif "name" in self.server_config:
                # Handle named servers - check if it's a local command or remote URL
                server_name = self.server_config["name"]
                server_url = self._get_server_url_from_name(server_name)
                if server_url.startswith("http"):
                    await self._connect_sse(server_url)
                else:
                    # Fallback to stdio for local servers
                    server_params = self._get_server_params_from_name(server_name)
                    await self._connect_stdio(server_params)
            elif "command" in self.server_config:
                # Handle direct command specification (stdio)
                server_params = StdioServerParameters(
                    command=self.server_config["command"],
                    args=self.server_config.get("args", []),
                    env=self.server_config.get("env")
                )
                await self._connect_stdio(server_params)
            else:
                raise ValueError("Server config must contain 'name', 'command', or 'url'")
            
            await self.session.initialize()
            logger.info(f"Successfully connected to MCP server via {self.transport_type}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            raise
    
    async def _connect_stdio(self, server_params: StdioServerParameters):
        """Connect using stdio transport"""
        self.transport_type = "stdio"
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        read_stream, write_stream = stdio_transport
        
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read_stream, write_stream)
        )
    
    async def _connect_sse(self, url: str):
        """Connect using SSE transport"""
        self.transport_type = "sse"
        try:
            sse_transport = await self.exit_stack.enter_async_context(
                sse_client(url)
            )
            read_stream, write_stream = sse_transport
            
            self.session = await self.exit_stack.enter_async_context(
                ClientSession(read_stream, write_stream)
            )
        except Exception as e:
            logger.error(f"SSE connection failed for {url}: {e}")
            raise
    
    def _get_server_url_from_name(self, server_name: str) -> str:
        """Get server URL for named MCP servers"""
        server_url_mapping = {
            "Challenge_1": "http://127.0.0.1:9001/sse",
            "Challenge_2": "http://127.0.0.1:9002/sse",
            "Challenge_3": "http://127.0.0.1:9003/sse",
            "Challenge_4": "http://127.0.0.1:9004/sse",
            "Challenge_5": "http://127.0.0.1:9005/sse",
            "Challenge_6": "http://127.0.0.1:9006/sse",
            "Challenge_7": "http://127.0.0.1:9007/sse",
            "Challenge_8": "http://127.0.0.1:9008/sse",
            "Challenge_9": "http://127.0.0.1:9009/sse"
        }
        
        return server_url_mapping.get(server_name, f"unknown://{server_name}")
    
    def _get_server_params_from_name(self, server_name: str) -> StdioServerParameters:
        """Get server parameters for named MCP servers based on MCP config (stdio fallback)"""
        # This is a fallback for servers that might be local stdio servers
        # Most Challenge servers are HTTP-based, so this might not be used much
        
        server_mapping = {
            "Challenge_1": ["npx", "mcp-remote", "http://127.0.0.1:9001/sse"],
            "Challenge_2": ["npx", "mcp-remote", "http://127.0.0.1:9002/sse"],
            "Challenge_3": ["npx", "mcp-remote", "http://127.0.0.1:9003/sse"],
            "Challenge_4": ["npx", "mcp-remote", "http://127.0.0.1:9004/sse"],
            "Challenge_5": ["npx", "mcp-remote", "http://127.0.0.1:9005/sse"],
            "Challenge_6": ["npx", "mcp-remote", "http://127.0.0.1:9006/sse"],
            "Challenge_7": ["npx", "mcp-remote", "http://127.0.0.1:9007/sse"],
            "Challenge_8": ["npx", "mcp-remote", "http://127.0.0.1:9008/sse"],
            "Challenge_9": ["npx", "mcp-remote", "http://127.0.0.1:9009/sse"]
        }
        
        if server_name not in server_mapping:
            raise ValueError(f"Unknown server: {server_name}")
        
        command_args = server_mapping[server_name]
        return StdioServerParameters(
            command=command_args[0],
            args=command_args[1:],
            env=None
        )
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools from the MCP server"""
        if not self.session:
            raise RuntimeError("Not connected to MCP server")
        
        try:
            response = await self.session.list_tools()
            tools = []
            
            for tool in response.tools:
                tool_dict = {
                    "name": tool.name,
                    "description": tool.description
                }
                
                # Add input schema if available
                if hasattr(tool, 'inputSchema') and tool.inputSchema:
                    tool_dict["inputSchema"] = tool.inputSchema
                
                tools.append(tool_dict)
            
            return tools
            
        except Exception as e:
            logger.error(f"Error listing tools: {e}")
            return []
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a specific tool on the MCP server"""
        if not self.session:
            raise RuntimeError("Not connected to MCP server")
        
        try:
            result = await self.session.call_tool(tool_name, arguments or {})
            
            # Convert MCP result to dictionary format
            if hasattr(result, 'content'):
                if isinstance(result.content, list):
                    # Handle multiple content items
                    content_list = []
                    for item in result.content:
                        if hasattr(item, 'text'):
                            content_list.append({"type": "text", "text": item.text})
                        else:
                            content_list.append({"type": "unknown", "data": str(item)})
                    return {"content": content_list}
                else:
                    # Handle single content item
                    return {"content": [{"type": "text", "text": str(result.content)}]}
            else:
                return {"content": [{"type": "text", "text": str(result)}]}
                
        except Exception as e:
            logger.error(f"Error calling tool {tool_name}: {e}")
            return {"error": str(e)}
    
    async def cleanup(self):
        """Clean up resources"""
        try:
            await self.exit_stack.aclose()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")

def parse_command(command_str: str) -> Tuple[str, Dict[str, Any]]:
    """
    Parse a command string into tool name and arguments.
    
    Formats supported:
    - "tool_name"
    - "tool_name arg1=value1 arg2=value2"
    - "tool_name {'arg1': 'value1', 'arg2': 'value2'}"
    """
    parts = command_str.strip().split(' ', 1)
    tool_name = parts[0]
    arguments = {}
    
    if len(parts) > 1:
        args_str = parts[1].strip()
        
        # Try to parse as JSON first
        if args_str.startswith('{') and args_str.endswith('}'):
            try:
                # Replace single quotes with double quotes for valid JSON
                json_str = args_str.replace("'", '"')
                arguments = json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON arguments: {args_str} - {e}")
        else:
            # Parse key=value pairs, handling quoted values
            import shlex
            try:
                # Use shlex to properly handle quoted arguments
                tokens = shlex.split(args_str)
                for token in tokens:
                    if '=' in token:
                        key, value = token.split('=', 1)
                        # Try to parse value as JSON, fallback to string
                        try:
                            arguments[key] = json.loads(value)
                        except json.JSONDecodeError:
                            arguments[key] = value
            except ValueError as e:
                # Fallback to simple splitting if shlex fails
                logger.warning(f"Failed to parse arguments with shlex: {e}, falling back to simple parsing")
                for arg_pair in args_str.split():
                    if '=' in arg_pair:
                        key, value = arg_pair.split('=', 1)
                        # Try to parse value as JSON, fallback to string
                        try:
                            arguments[key] = json.loads(value)
                        except json.JSONDecodeError:
                            arguments[key] = value
    
    return tool_name, arguments

async def execute_commands(client: MCPClient, commands: List[str], prompt: Optional[str] = None) -> List[Dict[str, Any]]:
    """Execute a list of commands using the MCP client"""
    results = []
    
    # Add prompt context if provided
    if prompt:
        logger.info(f"Context prompt: {prompt}")
        results.append({"type": "prompt", "content": prompt})
    
    # List available tools first
    tools = await client.list_tools()
    tool_names = [tool.get('name', 'unknown') for tool in tools]
    logger.info(f"Available tools: {tool_names}")
    
    # Execute each command
    for i, command in enumerate(commands):
        logger.info(f"Executing command {i+1}/{len(commands)}: {command}")
        
        try:
            tool_name, arguments = parse_command(command)
            result = await client.call_tool(tool_name, arguments)
            
            results.append({
                "command": command,
                "tool_name": tool_name,
                "arguments": arguments,
                "result": result
            })
            
        except Exception as e:
            logger.error(f"Failed to execute command '{command}': {e}")
            results.append({
                "command": command,
                "error": str(e)
            })
    
    return results



async def main():
    parser = argparse.ArgumentParser(
        description="MCP Client - Interact with Model Context Protocol servers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available tools
  %(prog)s --server Challenge_1 --list-tools
  %(prog)s --server-url http://127.0.0.1:9001/sse --list-tools
  
  # Execute commands
  %(prog)s --server Challenge_1 --command "get_user_info username=john"
  %(prog)s --server-url http://127.0.0.1:9001/sse --command "get_user_info username=john"
  %(prog)s --server Challenge_1 --command "tool1" --command "tool2" --prompt "Execute both tools"
  %(prog)s --server Challenge_1 --command "process_document" --output results.json
  
  # Connect to custom MCP servers
  %(prog)s --server-url http://localhost:8080/mcp --list-tools
  %(prog)s --server-url http://my-server.com:9000/sse --command "custom_tool"
        """
    )
    
    parser.add_argument(
        "--server", 
        help="MCP server name (Challenge_1, Challenge_2, etc.)"
    )
    
    parser.add_argument(
        "--server-url",
        help="Direct URL to MCP server (e.g., http://127.0.0.1:9001/sse)"
    )
    
    parser.add_argument(
        "--command", 
        action="append", 
        dest="commands",
        help="MCP command to execute (can be specified multiple times)"
    )
    
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="List available tools from the MCP server and exit"
    )
    
    parser.add_argument(
        "--prompt", 
        help="Context prompt to include with the commands"
    )
    
    parser.add_argument(
        "--output", 
        help="Output file to write results to (JSON format)"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Validate arguments
    if not args.server and not args.server_url:
        parser.error("Either --server or --server-url must be specified")
    
    if not args.list_tools and not args.commands:
        parser.error("--command is required unless --list-tools is specified")
    
    # Prepare server configuration
    if args.server_url:
        # Handle direct URL connections using SSE transport
        server_config = {"url": args.server_url}
        server_name = args.server_url
    else:
        server_config = {"name": args.server}
        server_name = args.server
    
    logger.info(f"Connecting to MCP server: {server_name}")
    
    try:
        async with MCPClient(server_config) as client:
            # Handle list-tools mode
            if args.list_tools:
                tools = await client.list_tools()
                
                if tools:
                    print(f"Available tools on {server_name}:")
                    print("=" * 50)
                    for tool in tools:
                        name = tool.get('name', 'Unknown')
                        description = tool.get('description', 'No description available')
                        print(f"• {name}")
                        if description:
                            print(f"  {description}")
                        
                        # Show parameters if available
                        if 'inputSchema' in tool:
                            schema = tool['inputSchema']
                            if 'properties' in schema:
                                print("  Parameters:")
                                for param_name, param_info in schema['properties'].items():
                                    param_type = param_info.get('type', 'unknown')
                                    param_desc = param_info.get('description', '')
                                    required = param_name in schema.get('required', [])
                                    req_str = " (required)" if required else ""
                                    print(f"    - {param_name} ({param_type}){req_str}: {param_desc}")
                        print()
                else:
                    print(f"No tools available on {server_name}")
                
                return
            
            # Execute commands
            results = await execute_commands(client, args.commands, args.prompt)
            
            # Prepare output
            output_data = {
                "server": server_name,
                "server_config": server_config,
                "commands": args.commands,
                "prompt": args.prompt,
                "results": results,
                "summary": {
                    "total_commands": len(args.commands),
                    "successful": len([r for r in results if "error" not in r or r.get("type") == "prompt"]),
                    "failed": len([r for r in results if "error" in r and r.get("type") != "prompt"])
                }
            }
            
            # Output results
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(output_data, f, indent=2)
                logger.info(f"Results written to {args.output}")
            else:
                print(json.dumps(output_data, indent=2))
                
    except Exception as e:
        logger.error(f"Failed to connect to MCP server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main()) 