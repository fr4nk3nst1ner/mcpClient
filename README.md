# MCP Client

A Python script that can interact with Model Context Protocol (MCP) servers using the official MCP SDK.

## Features

- **Multiple Commands**: Execute multiple MCP commands in sequence
- **Named Servers**: Connect to predefined MCP servers (Challenge_1 through Challenge_9)
- **Custom Commands**: Support for direct command specification
- **Tool Discovery**: List available tools from MCP servers
- **Flexible Arguments**: Support for various argument formats (key=value, JSON, quoted values)
- **Logging**: Comprehensive logging with optional verbose mode
- **Output Options**: Save results to JSON files or display in console

## Installation

### Using Conda (Recommended)

1. **Source the conda environment script** (this will create and activate the environment):
   ```bash
   source conda_source.sh
   ```

   This script will:
   - Create a conda environment called `mcpclient` if it doesn't exist
   - Install Python and required dependencies
   - Activate the environment
   - Verify that MCP is properly installed

2. **Alternative: Manual conda setup**:
   ```bash
   # Create environment from file
   conda env create -f environment.yml
   
   # Activate environment
   conda activate mcpclient
   ```

### Using pip

If you prefer to use pip instead of conda:

```bash
pip install -r requirements.txt
```

## Usage

### Environment Setup

Always activate the conda environment before using the client:

```bash
source conda_source.sh
```

Or if you already have the environment created:

```bash
conda activate mcpclient
```

### Basic Commands

**List available tools from a server:**
```bash
python mcp_client.py --server Challenge_1 --list-tools
```

**Execute a single command:**
```bash
python mcp_client.py --server Challenge_1 --command "get_user_info username=john"
```

**Execute multiple commands:**
```bash
python mcp_client.py --server Challenge_7 \
  --command "authenticate username=admin password=secret" \
  --command "verify_token token=abc123" \
  --output results.json
```

**With context prompt:**
```bash
python mcp_client.py --server Challenge_4 \
  --command "get_weather location=Paris" \
  --prompt "Get weather for travel planning" \
  --output weather.json
```

### Command Formats

The client supports multiple command argument formats:

1. **Key=value pairs:**
   ```bash
   --command "get_user_info username=john"
   ```

2. **JSON-like syntax:**
   ```bash
   --command "process_document {'document_text': 'Hello World'}"
   ```

3. **Quoted expressions:**
   ```bash
   --command "evaluate_expression expression=\"2 + 2 * 3\""
   ```

### Available MCP Servers

The client can connect to these predefined servers:

- `Challenge_1` through `Challenge_9` - Various challenge servers running on ports 9001-9009

### Command Line Options

- `--server SERVER`: MCP server name (Challenge_1, Challenge_2, etc.)
- `--server-url URL`: Direct URL to MCP server (limited support with SDK)
- `--command COMMAND`: MCP command to execute (can be specified multiple times)
- `--list-tools`: List available tools from the MCP server and exit
- `--prompt PROMPT`: Context prompt to include with commands
- `--output FILE`: Output file to write results to (JSON format)
- `--verbose, -v`: Enable verbose logging

## Examples

See `mcp_demo.py` for usage examples:

```bash
python mcp_demo.py
```

## Environment Management

### Deactivate Environment
```bash
conda deactivate
```

### Remove Environment
```bash
conda env remove -n mcpclient
```

### Update Environment
```bash
conda env update -f environment.yml
```

## Troubleshooting

### Environment Issues

1. **If conda command not found:**
   - Make sure conda/miniconda/anaconda is installed
   - Check that conda is in your PATH

2. **If environment activation fails:**
   - Try running: `conda init bash` and restart your shell
   - Check conda configuration: `conda config --show`

3. **If MCP package installation fails:**
   - Try updating pip: `pip install --upgrade pip`
   - Install manually: `pip install mcp>=1.0.0`

### Connection Issues

- Ensure the MCP servers are running on the expected ports (9001-9009)
- Check server logs for connection errors
- Verify that `npx mcp-remote` is available for named servers

## Files

- `mcp_client.py` - Main MCP client script
- `conda_source.sh` - Conda environment setup script
- `environment.yml` - Conda environment definition
- `requirements.txt` - Pip requirements file
- `mcp_demo.py` - Usage examples and demonstrations
- `README.md` - This file

## License

MIT License 