import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  XMarkIcon,
  ArrowRightIcon,
  CheckCircleIcon,
  ClockIcon
} from '@heroicons/react/24/solid';

/**
 * Modal component for displaying detailed trade information
 */
const TradeModal = ({ isOpen, onClose, trade }) => {
  // Format timestamp to readable format
  const formatTimestamp = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleString([], { 
      dateStyle: 'medium',
      timeStyle: 'medium'
    });
  };
  
  // If no trade or not open, don't render anything
  if (!isOpen || !trade) return null;

  return (
    <AnimatePresence>
      {isOpen && (
        // Backdrop with click handler to close
        <motion.div
          className="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={onClose}
        >
          {/* Modal content - stop propagation to prevent backdrop clicks from closing */}
          <motion.div
            className="glass-card-dark max-w-lg w-full mx-4 overflow-hidden"
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.9, opacity: 0 }}
            transition={{ type: "spring", duration: 0.4 }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="p-4 flex items-center justify-between border-b border-white/10">
              <h2 className="font-semibold text-lg">Trade Details</h2>
              <button
                onClick={onClose}
                className="rounded-full p-1 hover:bg-white/10 transition-colors"
              >
                <XMarkIcon className="w-5 h-5" />
              </button>
            </div>
            
            {/* Content */}
            <div className="p-4">
              {/* Transaction ID */}
              <div className="mb-4">
                <div className="text-xs text-white/60">Transaction ID</div>
                <div className="font-mono text-sm">{trade.trade_id}</div>
              </div>
              
              {/* Trading parties */}
              <div className="bg-white/5 rounded-lg p-4 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex flex-col">
                    <span className="text-xs text-white/60">Seller</span>
                    <span className="font-semibold text-green-400">{trade.seller}</span>
                  </div>
                  
                  <ArrowRightIcon className="w-5 h-5 text-white/50" />
                  
                  <div className="flex flex-col text-right">
                    <span className="text-xs text-white/60">Buyer</span>
                    <span className="font-semibold text-red-400">{trade.buyer}</span>
                  </div>
                </div>
              </div>
              
              {/* Transaction details */}
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div>
                  <div className="text-xs text-white/60">Energy Traded</div>
                  <div className="text-lg font-semibold">{trade.kwh.toFixed(2)} kWh</div>
                </div>
                <div className="text-right">
                  <div className="text-xs text-white/60">Price per kWh</div>
                  <div className="text-lg font-semibold">₹{trade.price.toFixed(2)}</div>
                </div>
              </div>
              
              {/* Total amount */}
              <div className="bg-indigo-900/20 rounded-lg p-4 mb-4">
                <div className="text-xs text-white/60">Total Amount</div>
                <div className="text-2xl font-bold">₹{(trade.kwh * trade.price).toFixed(2)}</div>
              </div>
              
              {/* Carbon credits - if available in the trade data */}
              {trade.carbon_credits && (
                <div className="bg-emerald-900/20 rounded-lg p-4 mb-4">
                  <div className="text-xs text-white/60">Carbon Credits Earned</div>
                  <div className="flex items-center">
                    <CheckCircleIcon className="w-5 h-5 text-emerald-400 mr-2" />
                    <span className="text-xl font-bold">{trade.carbon_credits} credits</span>
                  </div>
                  <div className="text-xs text-white/60 mt-1">
                    {trade.co2_avoided_kg.toFixed(2)} kg CO₂ avoided
                  </div>
                </div>
              )}
              
              {/* Timestamp */}
              <div className="flex items-center text-sm text-white/60">
                <ClockIcon className="w-4 h-4 mr-1" />
                {formatTimestamp(trade.timestamp)}
              </div>
            </div>
            
            {/* Footer */}
            <div className="bg-white/5 p-4 border-t border-white/10">
              <button
                onClick={onClose}
                className="w-full py-2 bg-white/10 hover:bg-white/20 rounded-lg transition-colors"
              >
                Close
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default TradeModal;
