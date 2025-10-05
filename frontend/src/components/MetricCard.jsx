import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { InformationCircleIcon } from '@heroicons/react/24/outline';
import Confetti from './Confetti';

const MetricCard = ({ 
  title, 
  value, 
  suffix = '',
  prefix = '',
  color = 'teal',
  isLoading = false,
  tooltip = '',
  showConfetti = false
}) => {
  const [prevValue, setPrevValue] = useState(value);
  const [isIncreased, setIsIncreased] = useState(false);
  const [playConfetti, setPlayConfetti] = useState(false);
  
  // Background color classes based on the provided color
  const bgColorClass = `from-${color}-500/30 to-${color}-600/20`;
  
  // Check if value has increased
  useEffect(() => {
    if (typeof value === 'number' && typeof prevValue === 'number' && value > prevValue) {
      setIsIncreased(true);
      
      // If this is a trade completion (and showConfetti is true), play confetti
      if (showConfetti) {
        setPlayConfetti(true);
        
        // Reset confetti after animation completes
        setTimeout(() => {
          setPlayConfetti(false);
        }, 2500);
      }
      
      // Reset increased state after animation
      setTimeout(() => {
        setIsIncreased(false);
      }, 1000);
    }
    
    setPrevValue(value);
  }, [value, prevValue, showConfetti]);
  
  // Default tooltips if not provided
  const getDefaultTooltip = () => {
    switch (title) {
      case "Total Energy Generated":
        return "Total kilowatt-hours (kWh) generated across all nodes in the microgrid network";
      case "Market Price":
        return "Current price per kWh based on supply and demand dynamics. Fluctuates with market conditions";
      case "Total CO₂ Avoided":
        return "Kilograms of carbon dioxide emissions avoided by using renewable energy instead of fossil fuels";
      case "Carbon Credits Issued":
        return "Number of carbon credits issued to energy producers. Each credit represents 5kg of CO₂ avoided";
      case "Available Energy":
        return "Your current available energy capacity that can be sold in the marketplace";
      default:
        return tooltip || "Click for more information";
    }
  };
  
  const tooltipContent = tooltip || getDefaultTooltip();
  
  return (
    <div className={`glass-card p-4 overflow-hidden relative bg-gradient-to-br ${bgColorClass} group`}>
      {/* Confetti animation */}
      <AnimatePresence>
        {playConfetti && <Confetti />}
      </AnimatePresence>
      
      <div className="relative z-10">
        <div className="flex justify-between items-center">
          <h3 className="text-sm font-medium text-gray-700">{title}</h3>
          
          {/* Info icon with tooltip */}
          <div className="relative">
            <InformationCircleIcon className="h-5 w-5 text-gray-500 hover:text-gray-700 cursor-help" />
            
            {/* Tooltip */}
            <motion.div 
              className="absolute z-20 invisible group-hover:visible bg-gray-900 text-white text-xs rounded py-2 px-3 right-0 -mt-2 w-48"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.2 }}
              style={{ top: "100%", marginTop: "8px" }}
            >
              {tooltipContent}
              <div className="absolute right-0 top-0 transform translate-x-1/4 -translate-y-1/2 rotate-45 w-2 h-2 bg-gray-900"></div>
            </motion.div>
          </div>
        </div>
        
        <div className="mt-2 flex items-end">
          {isLoading ? (
            <div className="h-8 w-24 bg-white/30 rounded animate-pulse"></div>
          ) : (
            <motion.div 
              className="text-2xl font-bold"
              animate={isIncreased ? {
                scale: [1, 1.1, 1],
                color: ['#000', color === 'teal' ? '#10B981' : 
                        color === 'emerald' ? '#10B981' : 
                        color === 'indigo' ? '#6366F1' : 
                        color === 'yellow' ? '#F59E0B' : 
                        color === 'blue' ? '#3B82F6' : '#10B981', '#000']
              } : {}}
              transition={{ duration: 0.5 }}
            >
              {`${prefix}${typeof value === 'number' ? value.toLocaleString() : value}${suffix}`}
            </motion.div>
          )}
        </div>
      </div>
      
      {/* Decorative background element */}
      <div 
        className="absolute right-0 top-0 -mr-6 -mt-6 w-24 h-24 rounded-full bg-white/10"
        aria-hidden="true"
      />
    </div>
  );
};

export default MetricCard;