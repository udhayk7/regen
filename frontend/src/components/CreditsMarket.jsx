import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  ShoppingBagIcon,
  CurrencyDollarIcon,
  CheckCircleIcon,
  BuildingOfficeIcon
} from '@heroicons/react/24/solid';
import apiService from '../services/api';

/**
 * Carbon credits marketplace component
 */
const CreditsMarket = ({ marketData = {}, carbonSummary = {}, onPurchase }) => {
  const [isLoading, setIsLoading] = useState(false);
  const [purchaseStatus, setPurchaseStatus] = useState(null);
  
  // Handle credit purchase
  const handleBuyCredits = async (order) => {
    setIsLoading(true);
    setPurchaseStatus(null);
    
    try {
      // Simulate a company buying credits from the marketplace
      const result = await apiService.carbon.simulateBuy(order);
      
      setPurchaseStatus({
        success: true,
        message: result.message || 'Purchase successful!',
        order
      });
      
      // Call the callback if provided
      if (onPurchase) {
        onPurchase(order);
      }
    } catch (error) {
      setPurchaseStatus({
        success: false,
        message: error.message || 'Failed to complete purchase',
        order
      });
    } finally {
      setIsLoading(false);
      
      // Clear status after 3 seconds
      setTimeout(() => {
        setPurchaseStatus(null);
      }, 3000);
    }
  };

  return (
    <motion.div
      className="glass-card h-full flex flex-col"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.2 }}
    >
      <div className="p-4 border-b border-white/20 flex justify-between items-center">
        <h2 className="font-semibold text-gray-800 flex items-center">
          <CurrencyDollarIcon className="w-5 h-5 mr-2 text-emerald-500" />
          Credits Marketplace
        </h2>
        
        <div className="text-xs py-1 px-2 rounded bg-white/30">
          1 Credit = ₹{carbonSummary.credit_market_price || '0.01'}
        </div>
      </div>
      
      {/* Purchase Status Message */}
      <AnimatePresence>
        {purchaseStatus && (
          <motion.div
            className={`p-3 ${purchaseStatus.success ? 'bg-green-500/20' : 'bg-red-500/20'} border-b border-white/10`}
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
          >
            <div className="flex items-center">
              {purchaseStatus.success ? (
                <CheckCircleIcon className="w-5 h-5 mr-2 text-green-500" />
              ) : (
                <CheckCircleIcon className="w-5 h-5 mr-2 text-red-500" />
              )}
              <span className="text-sm">{purchaseStatus.message}</span>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
      
      {/* Credits market listings */}
      <div className="flex-1 overflow-auto">
        {!marketData.orders || marketData.orders?.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-gray-500 p-4">
            <ShoppingBagIcon className="w-8 h-8 mb-2 opacity-50" />
            <p>No credits for sale</p>
            <p className="text-xs mt-1">Generate energy surplus to earn credits</p>
          </div>
        ) : (
          <ul className="divide-y divide-white/10">
            {marketData.orders.map((order, index) => (
              <motion.li 
                key={order.order_id}
                className="p-4"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: index * 0.1 }}
              >
                <div className="flex justify-between items-start">
                  <div>
                    <div className="font-medium">{order.node}</div>
                    <div className="text-xs text-gray-500">
                      {new Date(order.timestamp).toLocaleDateString()}
                    </div>
                  </div>
                  <div className="bg-emerald-100 text-emerald-800 rounded-full px-2 py-0.5 text-xs font-medium">
                    {order.credits} credits
                  </div>
                </div>
                
                <div className="mt-2 flex items-center justify-between">
                  <div>
                    <div className="text-xs text-gray-500">Price per credit</div>
                    <div className="font-semibold">₹{order.price_per_credit.toFixed(2)}</div>
                  </div>
                  <div>
                    <div className="text-xs text-gray-500">Total price</div>
                    <div className="font-semibold">₹{order.total_price.toFixed(2)}</div>
                  </div>
                  <button
                    className="flex items-center bg-indigo-500 hover:bg-indigo-600 text-white rounded-lg px-3 py-1 text-sm transition-colors"
                    onClick={() => handleBuyCredits(order)}
                    disabled={isLoading}
                  >
                    <BuildingOfficeIcon className="w-4 h-4 mr-1" />
                    Buy
                  </button>
                </div>
              </motion.li>
            ))}
          </ul>
        )}
      </div>
      
      {/* Summary footer */}
      <div className="p-4 bg-emerald-500/10 border-t border-white/20">
        <div className="flex justify-between items-center">
          <span className="text-xs font-medium text-gray-700">Available Credits</span>
          <span className="font-bold text-emerald-600">
            {marketData.credits_for_sale || 0}
          </span>
        </div>
      </div>
    </motion.div>
  );
};

export default CreditsMarket;
