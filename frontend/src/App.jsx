import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import MetricCard from './components/MetricCard';
import MapGrid from './components/MapGrid';
import TradeTable from './components/TradeTable';
import Leaderboard from './components/Leaderboard';
import SellEnergyModal from './components/SellEnergyModal';
import BuyEnergyModal from './components/BuyEnergyModal';
import BuyRequestModal from './components/BuyRequestModal';
import SellerRequestsPanel from './components/SellerRequestsPanel';
import AdminPanel from './components/AdminPanel';
import Toast from './components/Toast';
import BusinessImpact from './components/BusinessImpact';
import { useAuth } from './context/AuthContext';
import axios from 'axios';

function App() {
  const [isLoading, setIsLoading] = useState(false);
  const [totalGeneration, setTotalGeneration] = useState(45.2);
  const [marketPrice, setMarketPrice] = useState(12.35);
  const [co2Avoided, setCo2Avoided] = useState(28.7);
  const [creditsIssued, setCreditsIssued] = useState(5);
  const [availableEnergy, setAvailableEnergy] = useState(0);
  
  // Modals state
  const [isSellModalOpen, setIsSellModalOpen] = useState(false);
  const [isBuyModalOpen, setIsBuyModalOpen] = useState(false);
  const [isBuyRequestModalOpen, setIsBuyRequestModalOpen] = useState(false);
  const [isSellerRequestsPanelOpen, setIsSellerRequestsPanelOpen] = useState(false);
  const [isAdminPanelOpen, setIsAdminPanelOpen] = useState(false);
  
  // Toast state
  const [toast, setToast] = useState({ message: '', isVisible: false, type: 'success' });
  
  // Track if a trade was just completed (for confetti animation)
  const [tradeCompleted, setTradeCompleted] = useState(false);
  
  // Auth context
  const { user } = useAuth();
  
  // Simulated nodes data
  const [nodes, setNodes] = useState({
    HomeA: { node: "HomeA", generation_kwh: 5.2, consumption_kwh: 4.8, surplus_kwh: 0.4 },
    HomeB: { node: "HomeB", generation_kwh: 3.1, consumption_kwh: 4.3, surplus_kwh: -1.2 },
    HomeC: { node: "HomeC", generation_kwh: 4.5, consumption_kwh: 3.2, surplus_kwh: 1.3 },
    Shop1: { node: "Shop1", generation_kwh: 1.2, consumption_kwh: 7.5, surplus_kwh: -6.3 },
    EVStation: { node: "EVStation", generation_kwh: 0.9, consumption_kwh: 5.4, surplus_kwh: -4.5 }
  });

  // Simulated trades
  const [trades, setTrades] = useState([]);
  
  // Fetch user's available energy when logged in
  useEffect(() => {
    if (user) {
      fetchUserEnergy();
    }
  }, [user]);
  
  // Fetch user's available energy
  const fetchUserEnergy = async () => {
    if (!user) return;
    
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/energy_status?username=${user.username}`
      );
      
      if (response.status === 200 && response.data[user.username]) {
        setAvailableEnergy(response.data[user.username].available);
      }
    } catch (err) {
      console.error('Error fetching user energy:', err);
    }
  };
  
  // Show toast message
  const showToast = (message, type = 'success') => {
    setToast({ message, isVisible: true, type });
  };
  
  // Hide toast message
  const hideToast = () => {
    setToast({ ...toast, isVisible: false });
  };
  
  // Handlers for marketplace actions
  const handleSellSuccess = (data) => {
    // Update available energy with the remaining amount from the response
    if (data.remainingKwh !== undefined) {
      setAvailableEnergy(data.remainingKwh);
    }
    
    // Show success toast with remaining energy info
    showToast(`✅ Sold ${data.amount} kWh successfully! Remaining: ${data.remainingKwh.toFixed(1)} kWh.`, 'success');
  };
  
  const handleBuySuccess = (data) => {
    showToast(`Successfully purchased ${data.amount_kwh} kWh from ${data.seller}`);
    
    // Add the trade to the trades list
    const newTrade = {
      trade_id: data.id,
      seller: data.seller,
      buyer: data.buyer,
      kwh: data.amount_kwh,
      price: data.price_per_kwh,
      timestamp: data.timestamp,
      verified: false
    };
    
    setTrades([newTrade, ...trades].slice(0, 10));
    
    // Trigger confetti animation
    setTradeCompleted(true);
    setTimeout(() => setTradeCompleted(false), 2500);
    
    // Update metrics
    setTotalGeneration(prev => +(prev + data.amount_kwh * 0.1).toFixed(1));
    setCo2Avoided(prev => +(prev + data.amount_kwh * 0.9).toFixed(1));
    setCreditsIssued(prev => prev + Math.round(data.amount_kwh * 0.18));
    
    // Update available energy after purchase
    fetchUserEnergy();
  };
  
  const handleBuyRequestSuccess = (data) => {
    showToast(`Successfully requested ${data.amount_kwh} kWh from ${data.seller}`);
  };
  
  const handleRequestAcceptSuccess = (data) => {
    showToast(`Trade completed! ${data.amount_kwh} kWh sold to ${data.buyer}`);
    
    // Add the trade to the trades list
    const newTrade = {
      trade_id: data.id,
      seller: data.seller,
      buyer: data.buyer,
      kwh: data.amount_kwh,
      price: data.price_per_kwh,
      timestamp: data.timestamp,
      verified: false
    };
    
    setTrades([newTrade, ...trades].slice(0, 10));
    
    // Trigger confetti animation
    setTradeCompleted(true);
    setTimeout(() => setTradeCompleted(false), 2500);
    
    // Update metrics
    setTotalGeneration(prev => +(prev + data.amount_kwh * 0.1).toFixed(1));
    setCo2Avoided(prev => +(prev + data.amount_kwh * 0.9).toFixed(1));
    setCreditsIssued(prev => prev + (data.credits_earned || Math.round(data.amount_kwh * 0.18)));
    
    // Update available energy after trade
    fetchUserEnergy();
  };
  
  // Dummy handlers for buttons
  const handleSimulateStep = () => {
    setIsLoading(true);
    console.log("Simulate step clicked");
    
    // Simulate data changes after a step
    setTimeout(() => {
      setTotalGeneration(prev => +(prev + Math.random() * 2).toFixed(1));
      setMarketPrice(prev => +(prev + (Math.random() - 0.5)).toFixed(2));
      setCo2Avoided(prev => +(prev + Math.random() * 1.5).toFixed(1));
      setCreditsIssued(prev => prev + (Math.random() > 0.7 ? 1 : 0));
      
      // Update node values
      const updatedNodes = {...nodes};
      Object.keys(updatedNodes).forEach(nodeId => {
        const node = updatedNodes[nodeId];
        node.generation_kwh = +(node.generation_kwh + (Math.random() - 0.3)).toFixed(1);
        node.consumption_kwh = +(node.consumption_kwh + (Math.random() - 0.5)).toFixed(1);
        node.surplus_kwh = +(node.generation_kwh - node.consumption_kwh).toFixed(1);
      });
      setNodes(updatedNodes);
      
      // Update available energy
      fetchUserEnergy();
      
      setIsLoading(false);
    }, 500);
  };
  
  const handleRunTrade = () => {
    setIsLoading(true);
    console.log("Run market clicked");
    
    // Simulate market changes
    setTimeout(() => {
      setMarketPrice(prev => +(prev + (Math.random() - 0.5) * 2).toFixed(2));
      setCo2Avoided(prev => +(prev + Math.random() * 3).toFixed(1));
      setCreditsIssued(prev => prev + 1);
      
      // Simulate a trade
      const sellers = Object.values(nodes).filter(node => node.surplus_kwh > 0);
      const buyers = Object.values(nodes).filter(node => node.surplus_kwh < 0);
      
      if (sellers.length > 0 && buyers.length > 0) {
        const seller = sellers[Math.floor(Math.random() * sellers.length)];
        const buyer = buyers[Math.floor(Math.random() * buyers.length)];
        const amount = Math.min(seller.surplus_kwh, Math.abs(buyer.surplus_kwh));
        
        const newTrade = {
          trade_id: `trade-${Date.now()}`,
          id: `trade-${Date.now()}`,
          seller: seller.node,
          buyer: buyer.node,
          kwh: amount.toFixed(2),
          price: marketPrice,
          timestamp: new Date().toISOString(),
          verified: Math.random() > 0.5, // 50% chance of being verified for demo purposes
          verified_by: 'KSEB Admin'
        };
        
        setTrades([newTrade, ...trades].slice(0, 10));
        showToast(`New trade executed: ${seller.node} sold ${amount.toFixed(2)} kWh to ${buyer.node}`);
        
        // Trigger confetti animation
        setTradeCompleted(true);
        setTimeout(() => setTradeCompleted(false), 2500);
        
        // Update available energy after trade
        fetchUserEnergy();
      }
      
      setIsLoading(false);
    }, 500);
  };

  // Render marketplace buttons based on user role
  const renderMarketplaceButtons = () => {
    if (!user) return null;
    
    return (
      <div className="flex flex-wrap gap-2 mt-4">
        {user.role === 'prosumer' && (
          <>
            <button
              onClick={() => setIsSellModalOpen(true)}
              className="px-4 py-2 bg-teal-600 text-white rounded-lg hover:bg-teal-700 transition-colors"
            >
              Sell Energy
            </button>
            <button
              onClick={() => setIsSellerRequestsPanelOpen(true)}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            >
              View Requests
            </button>
          </>
        )}
        
        {user.role === 'consumer' && (
          <>
            <button
              onClick={() => setIsBuyModalOpen(true)}
              className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors"
            >
              Buy Energy
            </button>
            <button
              onClick={() => setIsBuyRequestModalOpen(true)}
              className="px-4 py-2 bg-cyan-600 text-white rounded-lg hover:bg-cyan-700 transition-colors"
            >
              Request Energy
            </button>
          </>
        )}
        
        {user.role === 'admin' && (
          <button
            onClick={() => setIsAdminPanelOpen(true)}
            className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
          >
            Monitor Trades
          </button>
        )}
      </div>
    );
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-500 via-emerald-500 to-indigo-600">
      <div className="container mx-auto px-4 py-6">
        <Header 
          onSimulateStep={handleSimulateStep} 
          onRunTrade={handleRunTrade} 
          isLoading={isLoading}
        />
        
        {/* Marketplace buttons */}
        {renderMarketplaceButtons()}
        
        {/* Metrics row */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6 mt-6">
          <MetricCard
            title="Total Energy Generated"
            value={totalGeneration}
            suffix=" kWh"
            color="yellow"
            isLoading={isLoading}
          />
          
          <MetricCard
            title="Market Price"
            value={marketPrice}
            prefix="₹"
            suffix="/kWh"
            color="emerald"
            isLoading={isLoading}
          />
          
          <MetricCard
            title="Total CO₂ Avoided"
            value={co2Avoided}
            suffix=" kg"
            color="indigo"
            isLoading={isLoading}
            showConfetti={tradeCompleted}
          />
          
          <MetricCard
            title="Carbon Credits Issued"
            value={creditsIssued}
            color="teal"
            isLoading={isLoading}
            showConfetti={tradeCompleted}
          />
          
          {user && user.role === 'prosumer' && (
            <MetricCard
              title="Available Energy"
              value={availableEnergy}
              suffix=" kWh"
              color="blue"
              isLoading={isLoading}
              tooltip="Your current available energy capacity that can be sold in the marketplace"
            />
          )}
        </div>
        
        {/* Main content grid */}
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6 mb-6">
          {/* Map Grid - Takes 3 columns on large screens */}
          <div className="lg:col-span-3" style={{height: "400px"}}>
            <MapGrid 
              nodes={nodes}
              trades={trades}
              isLoading={isLoading}
            />
          </div>
          
          {/* Leaderboard - Takes 1 column */}
          <div className="lg:col-span-1" style={{height: "400px"}}>
            <Leaderboard />
          </div>
        </div>
        
        {/* Trade Table */}
        <TradeTable trades={trades} />
        
        {/* Business Impact Section */}
        <BusinessImpact />
      </div>
      
      {/* Modals */}
      <SellEnergyModal 
        isOpen={isSellModalOpen} 
        onClose={() => setIsSellModalOpen(false)} 
        onSuccess={handleSellSuccess}
      />
      
      <BuyEnergyModal 
        isOpen={isBuyModalOpen} 
        onClose={() => setIsBuyModalOpen(false)} 
        onSuccess={handleBuySuccess}
      />
      
      <BuyRequestModal
        isOpen={isBuyRequestModalOpen}
        onClose={() => setIsBuyRequestModalOpen(false)}
        onSuccess={handleBuyRequestSuccess}
      />
      
      <SellerRequestsPanel
        isOpen={isSellerRequestsPanelOpen}
        onClose={() => setIsSellerRequestsPanelOpen(false)}
        onSuccess={handleRequestAcceptSuccess}
      />
      
      <AdminPanel 
        isOpen={isAdminPanelOpen} 
        onClose={() => setIsAdminPanelOpen(false)} 
      />
      
      {/* Toast notifications */}
      <Toast 
        message={toast.message}
        type={toast.type}
        isVisible={toast.isVisible}
        onClose={hideToast}
      />
    </div>
  );
}

export default App;