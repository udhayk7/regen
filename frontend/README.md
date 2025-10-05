# Microgrid Trade Simulator Frontend

A modern, responsive dashboard for visualizing energy trades between microgrids, built with React, Vite, Tailwind CSS, Framer Motion, and Recharts.

## Features

- Real-time visualization of energy generation and consumption
- Interactive grid map showing node status and animated trades
- Live charts for tracking energy flow and market price trends
- Carbon credits marketplace
- Trade history and detailed trade information
- Responsive design that works on desktop and mobile devices

## Tech Stack

- **React 18** - UI library
- **Vite** - Fast build tool and development server
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Animation library
- **Recharts** - Composable charting library
- **Heroicons** - Beautiful UI icons
- **Axios** - Promise-based HTTP client

## Getting Started

### Prerequisites

- Node.js 16+
- npm or yarn
- Backend server running (see main project README)

### Installation

1. Install dependencies:
```bash
npm install
# or
yarn
```

2. Create a `.env` file in the frontend directory with the backend URL:
```
VITE_API_URL=http://localhost:8000
```

### Development

Start the development server:
```bash
npm run dev
# or
yarn dev
```

The application will be available at http://localhost:5173 and will automatically reload when you make changes to the source code.

### Building for Production

Create an optimized production build:
```bash
npm run build
# or
yarn build
```

The build output will be in the `dist` directory.

### Previewing the Production Build

Preview the production build locally:
```bash
npm run preview
# or
yarn preview
```

## Project Structure

```
frontend/
├── src/                    # Source code
│   ├── assets/             # Static assets like images
│   ├── components/         # React components
│   ├── hooks/              # Custom React hooks
│   ├── services/           # API services
│   └── styles/             # Global styles
├── public/                 # Public assets
├── index.html              # HTML entry point
├── package.json            # Dependencies and scripts
├── vite.config.js          # Vite configuration
├── tailwind.config.cjs     # Tailwind CSS configuration
└── postcss.config.cjs      # PostCSS configuration
```

## Key Components

- **Header** - App header with simulation controls
- **MetricCard** - Animated cards displaying key metrics
- **MapGrid** - SVG-based visualization of the microgrid network
- **LiveChart** - Real-time charts for energy data
- **Leaderboard** - Ranking of nodes by performance
- **TradeTable** - History of energy trades
- **CreditsMarket** - Carbon credits marketplace
- **TradeModal** - Detailed view of individual trades

## Data Polling

The dashboard polls several backend endpoints:
- `/simulate/state` - Every 2.5 seconds for node data
- `/trade/history` - Every 3 seconds for trade history
- `/carbon/summary` - Every 7 seconds for carbon credits data
- `/carbon/marketplace` - Every 7 seconds for marketplace data

## License

This project is licensed under the MIT License.
