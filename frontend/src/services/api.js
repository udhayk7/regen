import axios from 'axios';

// Create axios instance with base URL from environment or default
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
});

// Handle response globally
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Simulation endpoints
export const simulationApi = {
  // Get current simulation state for all nodes
  getState: () => api.get('/simulate/state'),
  
  // Advance simulation by one step
  stepSimulation: () => api.get('/simulate/step'),
  
  // Get history for a specific node
  getNodeHistory: (node, limit = 200) => 
    api.get(`/simulate/history?node=${node}&limit=${limit}`)
};

// Trading endpoints
export const tradeApi = {
  // Run the trading engine on latest snapshot
  executeTrade: () => api.post('/trade/run'),
  
  // Get trade history
  getTradeHistory: (limit = 50) => 
    api.get(`/trade/history?limit=${limit}`)
};

// Carbon credits endpoints
export const carbonApi = {
  // Get carbon credits summary
  getSummary: () => api.get('/carbon/summary'),
  
  // Get carbon marketplace data
  getMarketplace: () => api.get('/carbon/marketplace'),
  
  // Get carbon transactions
  getTransactions: (limit = 20) => 
    api.get(`/carbon/transactions?limit=${limit}`),
  
  // Sell carbon credits
  sellCredits: (node, credits, pricePerCredit) => 
    api.post('/carbon/sell', {
      node,
      credits,
      price_per_credit: pricePerCredit
    }),
    
  // Simulate a company buying credits (this just triggers a trade for UI purposes)
  simulateBuy: (order) => {
    console.log('Company buying credits:', order);
    // In a real app, this would be an API call
    // For this demo, we just return a promise that resolves immediately
    return Promise.resolve({
      success: true,
      order_id: order.order_id,
      message: `Purchase of ${order.credits} credits successful`
    });
  }
};

// Advisor endpoints
export const advisorApi = {
  // Get recommendation for a specific node
  getRecommendation: (nodeId) => 
    api.get(`/advisor?sensor_id=${nodeId}`),
  
  // Get recommendations for all nodes
  getAllRecommendations: () => 
    api.get('/advisor/all')
};

// Combined API object
const apiService = {
  simulation: simulationApi,
  trade: tradeApi,
  carbon: carbonApi,
  advisor: advisorApi
};

export default apiService;
