import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';

const SellEnergyModal = ({ isOpen, onClose, onSuccess }) => {
  const [amount, setAmount] = useState(1);
  const [price, setPrice] = useState(10);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [availableEnergy, setAvailableEnergy] = useState(0);
  const [isValidAmount, setIsValidAmount] = useState(true);
  const [isShaking, setIsShaking] = useState(false);
  
  const { user } = useAuth();

  // Fetch available energy when modal opens
  useEffect(() => {
    if (isOpen && user) {
      fetchAvailableEnergy();
    }
  }, [isOpen, user]);

  // Validate amount whenever it changes
  useEffect(() => {
    const amountValue = parseFloat(amount);
    if (amountValue > availableEnergy) {
      setIsValidAmount(false);
      // Trigger shake animation
      setIsShaking(true);
      setTimeout(() => setIsShaking(false), 500);
    } else {
      setIsValidAmount(true);
    }
  }, [amount, availableEnergy]);

  const fetchAvailableEnergy = async () => {
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/energy_status?username=${user.username}`
      );
      
      if (response.status === 200 && response.data[user.username]) {
        const userData = response.data[user.username];
        setAvailableEnergy(userData.available);
        
        // If available energy is less than current amount, adjust it
        if (userData.available < parseFloat(amount)) {
          setAmount(Math.max(0.1, Math.floor(userData.available * 10) / 10));
        }
      }
    } catch (err) {
      console.error('Error fetching available energy:', err);
      setError('Could not fetch your available energy. Please try again.');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Double check amount is valid before submitting
    if (!isValidAmount) {
      setError('Not enough energy to sell!');
      return;
    }
    
    setError('');
    setIsLoading(true);
    
    try {
      const response = await axios.post(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/sell`,
        {
          seller: user.username,
          amount_kwh: parseFloat(amount),
          price_per_kwh: parseFloat(price)
        }
      );
      
      if (response.status === 200) {
        // Get remaining energy from response
        const remainingKwh = response.data.remaining_kwh || 0;
        
        onSuccess && onSuccess({
          amount: parseFloat(amount),
          price: parseFloat(price),
          id: response.data.id,
          remainingKwh
        });
        
        onClose();
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create sell offer. Please try again.');
      console.error('Error creating sell offer:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50"
          onClick={onClose}
        >
          <motion.div
            initial={{ y: -50, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: -50, opacity: 0 }}
            transition={{ type: 'spring', damping: 25, stiffness: 300 }}
            className="glass-card w-full max-w-md p-6 rounded-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="text-center mb-6">
              <h2 className="text-2xl font-bold bg-gradient-to-r from-teal-500 via-emerald-500 to-indigo-600 bg-clip-text text-transparent">
                Sell Energy
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Create a new sell offer for your surplus energy
              </p>
            </div>

            {error && (
              <div className="mb-4 p-3 bg-red-100 border border-red-200 text-red-700 rounded-lg text-sm">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit}>
              <div className="mb-4">
                <label htmlFor="amount" className="block text-sm font-medium text-gray-700 mb-1">
                  Amount (kWh)
                </label>
                <motion.div
                  animate={isShaking ? { x: [-5, 5, -5, 5, 0] } : {}}
                  transition={{ duration: 0.4 }}
                >
                  <input
                    id="amount"
                    type="number"
                    min="0.1"
                    step="0.1"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className={`w-full px-3 py-2 border ${!isValidAmount ? 'border-red-500 bg-red-50' : 'border-gray-300'} rounded-lg focus:outline-none focus:ring-2 ${!isValidAmount ? 'focus:ring-red-500' : 'focus:ring-teal-500'}`}
                    placeholder="Enter amount in kWh"
                    required
                  />
                </motion.div>
                <div className="mt-1 flex justify-between">
                  <p className="text-xs text-gray-500">
                    How much energy do you want to sell?
                  </p>
                  <p className={`text-xs font-medium ${isValidAmount ? 'text-green-600' : 'text-red-600'}`}>
                    Available: {availableEnergy.toFixed(1)} kWh
                  </p>
                </div>
                {!isValidAmount && (
                  <p className="mt-1 text-xs text-red-600 font-medium">
                    Not enough energy to sell!
                  </p>
                )}
              </div>

              <div className="mb-6">
                <label htmlFor="price" className="block text-sm font-medium text-gray-700 mb-1">
                  Price per kWh (₹)
                </label>
                <input
                  id="price"
                  type="number"
                  min="0.1"
                  step="0.1"
                  value={price}
                  onChange={(e) => setPrice(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
                  placeholder="Enter price per kWh"
                  required
                />
                <p className="mt-1 text-xs text-gray-500">
                  Current market price: ₹10-15 per kWh
                </p>
              </div>

              <div className="flex justify-between items-center mt-6">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isLoading || !isValidAmount || parseFloat(amount) <= 0}
                  className={`px-4 py-2 bg-gradient-to-r from-teal-500 to-emerald-600 text-white rounded-lg transition-all ${
                    isLoading || !isValidAmount || parseFloat(amount) <= 0 ? 'opacity-70 cursor-not-allowed' : 'hover:from-teal-600 hover:to-emerald-700'
                  }`}
                >
                  {isLoading ? 'Creating offer...' : 'Create Offer'}
                </button>
              </div>
            </form>

            <div className="mt-6 text-center text-xs text-gray-500">
              <p>Your energy will be available for purchase in the marketplace</p>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default SellEnergyModal;