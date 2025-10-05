#!/bin/bash
# Script to run the microgrid-trade-sim application locally
# This starts both the backend and frontend services

# Set colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================================${NC}"
echo -e "${BLUE}       Microgrid Trade Simulator - Local Setup          ${NC}"
echo -e "${BLUE}=========================================================${NC}"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${YELLOW}Python 3 not found. Please install Python 3.10 or higher.${NC}"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${YELLOW}Node.js not found. Please install Node.js 16 or higher.${NC}"
    exit 1
fi

# Create and activate Python virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "\n${GREEN}Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

# Determine activate script based on platform
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows (Git Bash or similar)
    ACTIVATE_SCRIPT="venv/Scripts/activate"
else
    # Unix-like (Linux, macOS)
    ACTIVATE_SCRIPT="venv/bin/activate"
fi

echo -e "\n${GREEN}Activating virtual environment...${NC}"
source "$ACTIVATE_SCRIPT"

# Install backend dependencies if not already installed
echo -e "\n${GREEN}Installing backend dependencies...${NC}"
cd backend
pip install -r requirements.txt

# Start backend server in the background
echo -e "\n${GREEN}Starting backend server...${NC}"
echo -e "${YELLOW}The server will be available at http://localhost:8000${NC}"
python -m uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!

# Go back to project root
cd ..

# Install frontend dependencies if not already installed
echo -e "\n${GREEN}Installing frontend dependencies...${NC}"
cd frontend
npm install

# Start frontend development server
echo -e "\n${GREEN}Starting frontend development server...${NC}"
echo -e "${YELLOW}The frontend will be available at http://localhost:5173${NC}"
echo -e "\n${BLUE}Press Ctrl+C to stop all services${NC}"

# Run the frontend server in the foreground
npm run dev

# When frontend server is stopped (Ctrl+C), also kill the backend server
kill $BACKEND_PID
