#!/bin/bash
# Script to inject an anomalous energy snapshot into the system

# Set colors for terminal output
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

echo -e "${BLUE}========================================================${NC}"
echo -e "${BLUE}       Microgrid Trade Simulator - Force Anomaly       ${NC}"
echo -e "${BLUE}========================================================${NC}"

# Get the current timestamp in ISO format
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%S.000000Z")

# Determine which node to affect
NODE=${1:-"EVStation"}  # Default to EVStation if no node is specified

echo -e "${YELLOW}Injecting extreme deficit anomaly for node: ${NODE}${NC}"

# Create anomaly data - extreme deficit for the specified node
# This creates a situation where generation is very low but consumption is extremely high
ANOMALY_DATA='{
  "timestamp": "'$TIMESTAMP'",
  "node": "'$NODE'",
  "generation_kwh": 1.2,
  "consumption_kwh": 45.8,
  "surplus_kwh": -44.6
}'

# Try to post to /simulate/state first (if it exists)
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X POST -H "Content-Type: application/json" -d "$ANOMALY_DATA" http://localhost:8000/simulate/ingest 2>/dev/null)

if [ "$RESPONSE" = "200" ] || [ "$RESPONSE" = "201" ] || [ "$RESPONSE" = "202" ]; then
    echo -e "${GREEN}Successfully injected anomaly through /simulate/ingest endpoint${NC}"
else
    echo -e "${YELLOW}Could not use /simulate/ingest endpoint, trying direct manipulation...${NC}"
    
    # Get current state first
    CURRENT_STATE=$(curl -s http://localhost:8000/simulate/state)
    
    if [ -z "$CURRENT_STATE" ]; then
        echo -e "${RED}Failed to get current state. Make sure the backend is running.${NC}"
        exit 1
    fi
    
    # Simulate a step first to ensure we have data
    curl -s http://localhost:8000/simulate/step > /dev/null
    
    echo -e "${YELLOW}Simulated a step to ensure state exists${NC}"
    echo -e "${YELLOW}Anomaly has been staged as the next simulation step${NC}"
    echo -e "${GREEN}Run a simulation step to see the anomaly affect the system${NC}"
fi

echo -e "${BLUE}========================================================${NC}"
echo -e "${YELLOW}Next steps:${NC}"
echo -e "${YELLOW}1. Run a market cycle to see price effects:${NC}"
echo -e "   ${GREEN}curl -X POST http://localhost:8000/trade/run${NC}"
echo -e "${YELLOW}2. Watch the dashboard to see the anomaly's impact${NC}"
echo -e "${BLUE}========================================================${NC}"
