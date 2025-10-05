#!/bin/bash
# Microgrid Trade Simulator Demo Script

# Set colors for terminal output
GREEN="\033[0;32m"
BLUE="\033[0;34m"
YELLOW="\033[1;33m"
RED="\033[0;31m"
BOLD="\033[1m"
NC="\033[0m" # No Color

echo -e "${BLUE}${BOLD}========================================================${NC}"
echo -e "${BLUE}${BOLD}       Microgrid Trade Simulator - Demo Script         ${NC}"
echo -e "${BLUE}${BOLD}========================================================${NC}"

# Get the absolute path of the project root directory
PROJECT_ROOT=$(cd "$(dirname "$0")" && pwd)
cd "$PROJECT_ROOT" || { echo -e "${RED}Failed to navigate to project root${NC}"; exit 1; }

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

# Create log directory if it doesn't exist
mkdir -p "$PROJECT_ROOT/logs"

echo -e "${YELLOW}Starting backend server...${NC}"

# Start the backend server in the background
cd "$PROJECT_ROOT/backend" || { echo -e "${RED}Failed to navigate to backend directory${NC}"; exit 1; }
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > "$PROJECT_ROOT/logs/backend.log" 2>&1 &
BACKEND_PID=$!

# Store the PID for later cleanup
echo $BACKEND_PID > "$PROJECT_ROOT/logs/backend.pid"

echo -e "${GREEN}Backend server started with PID $BACKEND_PID${NC}"
echo -e "${YELLOW}Waiting for server to initialize...${NC}"

# Wait for the server to start
sleep 2

# Check if the server is running
if ! curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${RED}Failed to start backend server. Check logs/backend.log for details.${NC}"
    exit 1
fi

echo -e "${GREEN}Backend server started successfully!${NC}"
echo -e "${BLUE}----------------------------------------${NC}"

# Initialize the simulation with multiple steps
echo -e "${YELLOW}Initializing simulation with 10 steps...${NC}"

for i in {1..10}; do
    echo -e "${BLUE}Running simulation step $i...${NC}"
    RESPONSE=$(curl -s http://localhost:8000/simulate/step)
    
    # Check if the response contains an error
    if [[ $RESPONSE == *"error"* ]]; then
        echo -e "${RED}Error in step $i: $RESPONSE${NC}"
        continue
    fi
    
    # Run a trade every 3rd step
    if [ $((i % 3)) -eq 0 ]; then
        echo -e "${BLUE}Executing trade for step $i...${NC}"
        TRADE_RESPONSE=$(curl -s -X POST http://localhost:8000/trade/run)
        
        # Extract and display trade information
        TRADES_COUNT=$(echo $TRADE_RESPONSE | grep -o '"executed_trades":[0-9]*' | cut -d':' -f2)
        PRICE=$(echo $TRADE_RESPONSE | grep -o '"market_price":[0-9.]*' | cut -d':' -f2)
        echo -e "${GREEN}Executed $TRADES_COUNT trades at price ₹$PRICE/kWh${NC}"
    fi
    
    # Small delay between steps
    sleep 0.5
done

echo -e "${GREEN}Simulation initialized with 10 steps!${NC}"
echo -e "${BLUE}----------------------------------------${NC}"

# Display instructions
echo -e "${YELLOW}${BOLD}NEXT STEPS:${NC}"
echo -e "${GREEN}1. Start the frontend:${NC}"
echo -e "${BOLD}   cd frontend && npm run dev${NC}"
echo -e ""
echo -e "${GREEN}2. Open the dashboard in your browser:${NC}"
echo -e "${BOLD}   http://localhost:5173${NC}"
echo -e ""
echo -e "${GREEN}3. Interact with the dashboard:${NC}"
echo -e "   - Click ${BOLD}Run Market${NC} to execute trades"
echo -e "   - Click ${BOLD}Step Simulation${NC} to advance the simulation"
echo -e "   - Watch the animated trade flows and metrics update"
echo -e ""
echo -e "${YELLOW}To inject an anomaly (high consumption event):${NC}"
echo -e "${BOLD}   ./scripts/force_anomaly.sh${NC}"
echo -e ""
echo -e "${RED}To stop the backend server when done:${NC}"
echo -e "${BOLD}   kill \$(cat logs/backend.pid)${NC}"
echo -e "${BLUE}========================================================${NC}"
