# Microgrid Trade Simulator Demo

This guide provides a quick demonstration of the Microgrid Trade Simulator application, showing how to set up and use the core features.

## Setup

1. Clone this repository
2. Set up the environment:

```bash
# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt
cd ..

# Install frontend dependencies
cd frontend
npm install
cd ..
```

## Running the Application

The simplest way to run both services is with the provided script:

```bash
bash scripts/run_local.sh
```

Alternatively, you can start each service separately:

**Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

## Demo Steps

1. Access the frontend at http://localhost:5173
2. Verify the API connection status shows "Connected Successfully"
3. Check the health endpoint directly at http://localhost:8000/health

## Next Steps

After this basic demo, you can:

1. Explore the data visualization features
2. Run trade simulations between microgrids
3. Analyze energy surplus/deficit patterns
4. Generate optimal trade recommendations
