import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronUpIcon, ChevronDownIcon } from '@heroicons/react/24/outline';

const BusinessImpact = () => {
  const [isExpanded, setIsExpanded] = useState(false);

  const toggleExpand = () => {
    setIsExpanded(!isExpanded);
  };

  return (
    <div className="glass-card mt-6 overflow-hidden">
      {/* Header with gradient border */}
      <div 
        className="p-4 flex items-center justify-between cursor-pointer"
        onClick={toggleExpand}
        style={{
          borderTop: '3px solid',
          borderImageSlice: 1,
          borderImageSource: 'linear-gradient(to right, #10b981, #3b82f6)'
        }}
      >
        <h2 className="text-lg font-semibold text-gray-800">Business Impact & Vision</h2>
        <button className="text-gray-500 hover:text-gray-700">
          {isExpanded ? (
            <ChevronUpIcon className="h-5 w-5" />
          ) : (
            <ChevronDownIcon className="h-5 w-5" />
          )}
        </button>
      </div>

      {/* Collapsible content */}
      <AnimatePresence initial={false}>
        {isExpanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: "easeInOut" }}
            className="overflow-hidden"
          >
            <div className="p-4 pt-2 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              {/* Vision */}
              <div className="p-4 bg-white/30 rounded-lg">
                <div className="flex items-start">
                  <span className="text-2xl mr-2">💡</span>
                  <div>
                    <h3 className="font-medium text-gray-800">Vision</h3>
                    <p className="text-sm text-gray-600 mt-1">
                      Community microgrids enabling peer-to-peer energy exchange.
                    </p>
                  </div>
                </div>
              </div>

              {/* Governance */}
              <div className="p-4 bg-white/30 rounded-lg">
                <div className="flex items-start">
                  <span className="text-2xl mr-2">🏛️</span>
                  <div>
                    <h3 className="font-medium text-gray-800">Local Governance</h3>
                    <p className="text-sm text-gray-600 mt-1">
                      Trades verified by KSEB / Panchayat.
                    </p>
                  </div>
                </div>
              </div>

              {/* Environmental Impact */}
              <div className="p-4 bg-white/30 rounded-lg">
                <div className="flex items-start">
                  <span className="text-2xl mr-2">🌱</span>
                  <div>
                    <h3 className="font-medium text-gray-800">Impact</h3>
                    <p className="text-sm text-gray-600 mt-1">
                      1kWh traded = 0.9kg CO₂ avoided = 0.18 carbon credits.
                    </p>
                  </div>
                </div>
              </div>

              {/* Business Model */}
              <div className="p-4 bg-white/30 rounded-lg">
                <div className="flex items-start">
                  <span className="text-2xl mr-2">💰</span>
                  <div>
                    <h3 className="font-medium text-gray-800">Business Model</h3>
                    <p className="text-sm text-gray-600 mt-1">
                      SaaS for microgrid simulation & planning.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Additional details */}
            <div className="px-4 pb-4">
              <div className="p-4 bg-white/20 rounded-lg">
                <h3 className="font-medium text-gray-800 mb-2">How It Works</h3>
                <p className="text-sm text-gray-600">
                  Our platform enables local communities to create energy microgrids where neighbors can buy and sell excess renewable energy. 
                  This reduces dependency on the main grid, lowers electricity costs, and generates verifiable carbon credits. 
                  The system uses smart contracts to ensure transparent, secure transactions that are verified by local authorities.
                </p>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default BusinessImpact;
