import React, { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import LoginModal from './LoginModal';
import { motion, AnimatePresence } from 'framer-motion';
import { InformationCircleIcon } from '@heroicons/react/24/outline';
import axios from 'axios';

const Header = ({ onSimulateStep, onRunTrade, isLoading }) => {
  const [isLoginModalOpen, setIsLoginModalOpen] = useState(false);
  const [isRoleDropdownOpen, setIsRoleDropdownOpen] = useState(false);
  const [isInfoTooltipOpen, setIsInfoTooltipOpen] = useState(false);
  const [greenScore, setGreenScore] = useState({ co2Saved: 0, credits: 0 });
  const [scoreIncreased, setScoreIncreased] = useState(false);
  const { user, logout, isAuthenticated, login } = useAuth();
  const dropdownRef = useRef(null);
  const infoTooltipRef = useRef(null);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
        setIsRoleDropdownOpen(false);
      }
      if (infoTooltipRef.current && !infoTooltipRef.current.contains(event.target)) {
        setIsInfoTooltipOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  // Fetch green score data
  useEffect(() => {
    if (isAuthenticated) {
      fetchGreenScore();
      
      // Set up polling interval for green score
      const interval = setInterval(fetchGreenScore, 15000); // Every 15 seconds
      
      return () => clearInterval(interval);
    }
  }, [isAuthenticated, user]);

  const fetchGreenScore = async () => {
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/leaderboard`
      );
      
      if (response.status === 200) {
        const data = response.data;
        
        // Find current user in green efficiency data
        const userGreenData = data.green_efficiency.find(item => item.user === user?.username);
        
        if (userGreenData) {
          const newScore = {
            co2Saved: userGreenData.co2_saved || 0,
            credits: Math.round(userGreenData.co2_saved * 0.2) || 0 // 5kg CO2 = 1 credit
          };
          
          // Check if score increased
          if (newScore.co2Saved > greenScore.co2Saved || newScore.credits > greenScore.credits) {
            setScoreIncreased(true);
            
            // Reset animation after 2 seconds
            setTimeout(() => {
              setScoreIncreased(false);
            }, 2000);
          }
          
          setGreenScore(newScore);
        }
      }
    } catch (err) {
      console.error('Error fetching green score:', err);
    }
  };

  // Quick role switching for testing
  const handleRoleSwitch = async (role) => {
    // Map roles to demo users
    const roleToUser = {
      'prosumer': { username: 'homeA', password: '123' },
      'consumer': { username: 'shop1', password: '123' },
      'admin': { username: 'admin', password: 'admin' }
    };

    const selectedUser = roleToUser[role];
    if (selectedUser) {
      // First logout if already logged in
      if (isAuthenticated) {
        logout();
      }
      
      // Then login as the new role
      await login(selectedUser.username, selectedUser.password);
      setIsRoleDropdownOpen(false);
    }
  };

  return (
    <>
      <div className="glass-card flex items-center justify-between p-4 mb-6 relative">
        {/* Logo and Title */}
        <div className="flex items-center">
          <div className="w-12 h-12 mr-3 bg-white/30 rounded-full flex items-center justify-center">
            <span className="text-white font-bold text-xl">M</span>
          </div>
          <div>
            <h1 className="text-2xl font-bold bg-gradient-to-r from-teal-500 via-emerald-500 to-indigo-600 bg-clip-text text-transparent">
              Microgrid Trade Simulator
            </h1>
            <p className="text-xs text-gray-600">Real-time energy trading simulation</p>
          </div>
        </div>

        {/* Info Icon with Tooltip */}
        <div className="absolute top-4 right-4" ref={infoTooltipRef}>
          <button 
            onClick={() => setIsInfoTooltipOpen(!isInfoTooltipOpen)}
            className="text-gray-500 hover:text-gray-700"
          >
            <InformationCircleIcon className="h-6 w-6" />
          </button>
          
          <AnimatePresence>
            {isInfoTooltipOpen && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -10 }}
                transition={{ duration: 0.2 }}
                className="absolute right-0 mt-2 w-72 bg-white rounded-md shadow-lg z-50 p-3 text-sm"
              >
                <h3 className="font-medium text-gray-800 mb-2">Microgrid Roles:</h3>
                <ul className="space-y-1 text-gray-600">
                  <li className="flex items-start">
                    <span className="mr-2">⚡</span>
                    <span>Houses simulate solar prosumers who generate and sell excess energy.</span>
                  </li>
                  <li className="flex items-start">
                    <span className="mr-2">🛒</span>
                    <span>Shops request energy from the marketplace as consumers.</span>
                  </li>
                  <li className="flex items-start">
                    <span className="mr-2">🏛️</span>
                    <span>Admin verifies trades and tracks carbon credits.</span>
                  </li>
                </ul>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Controls */}
        <div className="flex items-center space-x-3">
          {/* Green Score */}
          {isAuthenticated && user?.role === 'prosumer' && (
            <motion.div 
              className="px-3 py-2 bg-green-500/20 text-green-800 rounded-lg flex items-center mr-2"
              animate={scoreIncreased ? { scale: [1, 1.1, 1] } : {}}
              transition={{ duration: 0.5 }}
            >
              <span className="mr-1">🏆</span>
              <div>
                <span className="text-sm font-medium">Green Score</span>
                <div className="text-xs">
                  {greenScore.co2Saved.toFixed(1)} kg CO₂ • {greenScore.credits} credits
                </div>
              </div>
            </motion.div>
          )}
          
          <button
            className="flex items-center px-3 py-2 bg-teal-500 text-white rounded-lg hover:bg-teal-600 transition-colors"
            onClick={onSimulateStep}
            disabled={isLoading}
          >
            <span>Step Simulation</span>
          </button>

          <button
            className="flex items-center px-3 py-2 bg-emerald-500 text-white rounded-lg hover:bg-emerald-600 transition-colors"
            onClick={onRunTrade}
            disabled={isLoading}
          >
            <span>Run Market</span>
          </button>

          {/* Role Switcher Dropdown */}
          <div className="relative ml-2" ref={dropdownRef}>
            <button
              onClick={() => setIsRoleDropdownOpen(!isRoleDropdownOpen)}
              className="px-3 py-2 bg-indigo-500 text-white rounded-lg hover:bg-indigo-600 transition-colors flex items-center"
            >
              <span>Switch Role</span>
              <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
              </svg>
            </button>
            
            <AnimatePresence>
              {isRoleDropdownOpen && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.2 }}
                  className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg z-50"
                >
                  <div className="py-1">
                    <button
                      onClick={() => handleRoleSwitch('prosumer')}
                      className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      Prosumer (homeA)
                    </button>
                    <button
                      onClick={() => handleRoleSwitch('consumer')}
                      className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      Consumer (shop1)
                    </button>
                    <button
                      onClick={() => handleRoleSwitch('admin')}
                      className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    >
                      Admin (admin)
                    </button>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Authentication */}
          {isAuthenticated ? (
            <div className="flex items-center ml-4">
              <div className="mr-3">
                <div className="text-sm font-medium text-white">
                  {user.username}
                </div>
                <div className="text-xs text-white/70">
                  {user.role.charAt(0).toUpperCase() + user.role.slice(1)}
                </div>
              </div>
              <button
                onClick={logout}
                className="px-3 py-2 bg-white/20 hover:bg-white/30 text-white text-sm rounded-lg transition-colors"
              >
                Logout
              </button>
            </div>
          ) : (
            <button
              onClick={() => setIsLoginModalOpen(true)}
              className="px-3 py-2 bg-white/20 hover:bg-white/30 text-white text-sm rounded-lg transition-colors ml-4"
            >
              Login
            </button>
          )}
        </div>
      </div>
      
      {/* Login Modal */}
      <LoginModal 
        isOpen={isLoginModalOpen} 
        onClose={() => setIsLoginModalOpen(false)} 
      />
    </>
  );
};

export default Header;