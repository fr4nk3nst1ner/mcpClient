#!/bin/bash
# Source this file to activate the mcpclient conda environment
# Usage: source conda_source.sh

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ENV_NAME="mcpclient"

echo -e "${GREEN}Setting up MCP Client conda environment...${NC}"

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo -e "${RED}Error: conda is not installed or not in PATH${NC}"
    return 1
fi

# Check if environment already exists
if conda env list | grep -q "^${ENV_NAME}"; then
    echo -e "${YELLOW}Environment '${ENV_NAME}' already exists, activating...${NC}"
else
    echo -e "${YELLOW}Creating conda environment '${ENV_NAME}'...${NC}"
    if [ -f "environment.yml" ]; then
        conda env create -f environment.yml
        if [ $? -ne 0 ]; then
            echo -e "${RED}Failed to create environment from environment.yml${NC}"
            return 1
        fi
    else
        # Fallback: create environment manually
        conda create -n "${ENV_NAME}" python>=3.8 pip -y
        if [ $? -ne 0 ]; then
            echo -e "${RED}Failed to create conda environment${NC}"
            return 1
        fi
        
        # Activate and install packages
        conda activate "${ENV_NAME}"
        pip install mcp>=1.0.0 aiohttp>=3.8.0
        if [ $? -ne 0 ]; then
            echo -e "${RED}Failed to install packages${NC}"
            return 1
        fi
    fi
fi

# Activate the environment
echo -e "${YELLOW}Activating environment '${ENV_NAME}'...${NC}"
conda activate "${ENV_NAME}"

if [ $? -eq 0 ]; then
    echo -e "${GREEN}Successfully activated conda environment '${ENV_NAME}'${NC}"
    echo -e "${GREEN}Python location: $(which python)${NC}"
    echo -e "${GREEN}Python version: $(python --version)${NC}"
    
    # Check if MCP is installed
    if python -c "import mcp" 2>/dev/null; then
        echo -e "${GREEN}MCP package is available${NC}"
    else
        echo -e "${YELLOW}Installing MCP package...${NC}"
        pip install mcp>=1.0.0
    fi
    
    echo -e "${GREEN}Environment setup complete!${NC}"
    echo -e "${YELLOW}You can now run: python mcp_client.py --help${NC}"
else
    echo -e "${RED}Failed to activate environment '${ENV_NAME}'${NC}"
    return 1
fi 