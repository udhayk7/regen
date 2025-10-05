# Microgrid Trade Simulator Demo Playbook

This document provides a step-by-step guide for demonstrating the Microgrid Trade Simulator platform. Follow this playbook to showcase the system's capabilities in a structured and engaging manner.

## Demo Preparation

1. Ensure you have the following software installed:
   - Python 3.10+
   - Node.js 16+
   - npm

2. Clone the repository (if you haven't already):
   ```bash
   git clone https://github.com/yourusername/microgrid-trade-sim.git
   cd microgrid-trade-sim
   ```

3. Install dependencies:
   ```bash
   # Backend dependencies
   cd backend
   pip install -r requirements.txt
   cd ..
   
   # Frontend dependencies
   cd frontend
   npm install
   cd ..
   ```

## Demo Scenario

### 1. Start the System

Start by launching the backend server and populating initial data:

```bash
# From the project root directory
./scripts/run_all_local.sh
```

This script:
- Starts the backend server in the background
- Populates the system with initial simulation data
- Executes a few trades to establish a baseline market

Next, start the frontend development server:

```bash
cd frontend
npm run dev
```

Open the dashboard URL displayed in the terminal (typically http://localhost:5173 or similar).

### 2. Explain the Dashboard Components

When the dashboard loads, guide your audience through each component:

#### Header Section
- **Logo and Title**: Introduce the Microgrid Trade Simulator
- **Control Buttons**: Explain the "Step Simulation" and "Run Market" actions

#### Metrics Row
- **Total Energy Generated**: Shows aggregated energy production across all nodes
- **Market Price**: Current energy price per kWh that fluctuates based on supply/demand
- **Total CO₂ Avoided**: Environmental impact metric showing carbon emissions avoided
- **Carbon Credits Issued**: Number of carbon credits generated from renewable energy

#### Grid Map
- Point out the visual representation of the microgrid network
- Explain the color coding: green (surplus), red (deficit), yellow (balanced)
- Show how nodes are connected and energy flows between them

#### Charts
- Explain the energy generation and consumption trends
- Point out the price history chart showing market fluctuations

#### Leaderboard & Credits Marketplace
- Show how nodes are ranked by energy contribution
- Explain the carbon credits marketplace where credits can be bought and sold

#### Trade History
- Highlight the record of energy transactions between nodes

### 3. Demonstrate Live Trading

1. Click the "Step Simulation" button 2-3 times to generate new energy data
   - Point out how node colors change as energy surpluses and deficits shift
   - Explain how energy generation varies based on simulated conditions

2. Click the "Run Market" button to execute trades
   - Watch for animated arcs showing energy flow between seller and buyer nodes
   - Point out trade history updates with new transactions
   - Highlight how carbon credits increase for selling nodes

### 4. Demonstrate Anomaly Scenario

1. Inject an anomalous energy event:
   ```bash
   # From the project root in a new terminal
   ./scripts/force_anomaly.sh EVStation
   ```

2. Click "Step Simulation" to integrate the anomaly into the system
   - Point out the sudden extreme deficit at the EVStation node
   - Explain how this simulates a real-world scenario (e.g., rapid EV charging demand)

3. Click "Run Market" to see the market response
   - Point out the price spike due to high demand and limited supply
   - Explain how the market automatically balances by incentivizing sellers

4. Click "Step Simulation" again to show system recovery
   - Show how the system gradually returns to equilibrium

### 5. Demonstrate Carbon Credits

1. Navigate to the Carbon Credits section
   - Show the accumulated credits for nodes that have sold energy
   - Explain how these represent quantified environmental benefits

2. Demonstrate a carbon credit sale:
   - Select a node with credits and create a sell order
   - Explain how companies can purchase these credits for sustainability goals
   - Show the transaction record and value exchange

### 6. Business Impact & Value Proposition

Conclude the demo by emphasizing the key business benefits:

- **Decentralized Energy Markets**: Enables peer-to-peer energy trading without central intermediaries
- **Financial Optimization**: Reduces energy costs for consumers and creates revenue for producers
- **Grid Resilience**: Improves stability through distributed generation and local consumption
- **Environmental Impact**: Quantifies and monetizes carbon reduction through verifiable credits
- **Data-Driven Insights**: Provides actionable intelligence for optimizing energy usage
- **Scalable Architecture**: Designed to grow from neighborhood microgrids to regional networks

### 7. Next Steps & Discussion

End with potential next steps for implementation:

- Integration with physical smart meters and IoT devices
- Blockchain-based verification of energy transfers and carbon credits
- Machine learning for predictive demand and generation modeling
- Mobile app development for consumer engagement
- Regulatory compliance features for different energy markets

Invite questions and discussion about specific use cases or implementation scenarios.
