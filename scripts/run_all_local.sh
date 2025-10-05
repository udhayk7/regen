#!/bin/bash
# Script to start the backend server and populate initial data for the demo

# Set colors for terminal output
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
NC="\033[0m" # No Color

echo -e "${BLUE}========================================================${NC}"
echo -e "${BLUE}       Microgrid Trade Simulator - Local Setup         ${NC}"
echo -e "${BLUE}========================================================${NC}"

# Navigate to project root
PROJECT_ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$PROJECT_ROOT" || { echo -e "${RED}Failed to navigate to project root${NC}"; exit 1; }

echo -e "${GREEN}Starting backend server...${NC}"

# Check if the backend server is already running
if netstat -tuln | grep ":8000" > /dev/null 2>&1; then
    echo -e "${YELLOW}Port 8000 is already in use. Killing existing process...${NC}"
    # Find and kill the process using port 8000
    PID=$(lsof -ti:8000)
    if [ -n "$PID" ]; then
        kill -9 "$PID"
        echo -e "${GREEN}Killed process $PID${NC}"
    fi
fi

# Start the backend server in the background and redirect output to log file
cd "$PROJECT_ROOT/backend" || { echo -e "${RED}Failed to navigate to backend directory${NC}"; exit 1; }
python3 -m uvicorn app.main:app --port 8000 &> log.txt &

# Wait for the server to start
echo -e "${YELLOW}Waiting for backend server to start...${NC}"
sleep 1

# Check if the server is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${RED}Failed to start backend server. Check backend/log.txt for details.${NC}"
    exit 1
fi

echo -e "${GREEN}Backend server started successfully!${NC}"
echo -e "${BLUE}----------------------------------------${NC}"

# Populate initial data
echo -e "${GREEN}Generating initial simulation data...${NC}"

for i in {1..6}; do
    echo -e "${YELLOW}Running simulation step $i...${NC}"
    curl -s http://localhost:8000/simulate/step > /dev/null
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}Failed to run simulation step $i${NC}"
        continue
    fi
    
    # Execute a trade every second step
    if [ $((i % 2)) -eq 0 ]; then
        echo -e "${YELLOW}Executing trade for step $i...${NC}"
        curl -s -X POST http://localhost:8000/trade/run > /dev/null
    fi
    
    # Small delay between steps
    sleep 0.5
done

echo -e "${BLUE}----------------------------------------${NC}"
echo -e "${GREEN}Initial data generation complete!${NC}"
echo -e "${GREEN}Backend is running on http://localhost:8000${NC}"

# Print instructions for starting the frontend
echo -e "${BLUE}========================================================${NC}"
echo -e "${YELLOW}Next steps:${NC}"
echo -e "${YELLOW}1. Start the frontend development server:${NC}"
echo -e "   ${GREEN}cd frontend && npm run dev${NC}"
echo -e "${YELLOW}2. Open the dashboard in your browser (use the URL shown in the terminal)${NC}"
echo -e "${BLUE}========================================================${NC}"
