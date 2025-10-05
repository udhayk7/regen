import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';
import { CheckCircleIcon, XCircleIcon } from '@heroicons/react/24/outline';
import Toast from './Toast';

const SellerRequestsPanel = ({ isOpen, onClose, onSuccess }) => {
  const [requests, setRequests] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState('');
  const [processingId, setProcessingId] = useState(null);
  const [toast, setToast] = useState({ message: '', isVisible: false, type: 'success' });
  
  const { user } = useAuth();

  // Fetch pending requests when panel opens
  useEffect(() => {
    if (isOpen && user) {
      fetchRequests();
    }
  }, [isOpen, user]);

  const fetchRequests = async () => {
    if (!user) return;
    
    setIsLoading(true);
    setError('');
    
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/requests`,
        { params: { seller: user.username } }
      );
      
      if (response.status === 200) {
        setRequests(response.data);
      }
    } catch (err) {
      setError('Failed to fetch pending requests. Please try again.');
      console.error('Error fetching requests:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRequestAction = async (requestId, action) => {
    setIsProcessing(true);
    setProcessingId(requestId);
    setError('');
    
    try {
      const response = await axios.post(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/respond`,
        {
          request_id: requestId,
          action: action // 'accept' or 'reject'
        }
      );
      
      if (response.status === 200) {
        // Remove the processed request from the list
        setRequests(requests.filter(req => req.id !== requestId));
        
        // If accepted, notify parent component and show success toast
        if (action === 'accept') {
          // Calculate approximate credits earned (0.9kg CO2 per kWh * 0.2 credits per kg)
          const tradeData = response.data;
          const creditsEarned = Math.round(tradeData.amount_kwh * 0.9 * 0.2);
          
          // Show success toast with credits earned
          setToast({
            message: `Trade successful! +${creditsEarned} credits earned!`,
            isVisible: true,
            type: 'success'
          });
          
          // Hide toast after 5 seconds
          setTimeout(() => {
            setToast(prev => ({ ...prev, isVisible: false }));
          }, 5000);
          
          // Notify parent component
          onSuccess && onSuccess({
            ...tradeData,
            credits_earned: creditsEarned
          });
        }
      }
    } catch (err) {
      setError(err.response?.data?.detail || `Failed to ${action} request. Please try again.`);
      console.error(`Error ${action}ing request:`, err);
    } finally {
      setIsProcessing(false);
      setProcessingId(null);
    }
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString();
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
            className="glass-card w-full max-w-2xl p-6 rounded-xl max-h-[80vh] overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="text-center mb-6">
              <h2 className="text-2xl font-bold bg-gradient-to-r from-teal-500 via-emerald-500 to-indigo-600 bg-clip-text text-transparent">
                Pending Buy Requests
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Review and respond to energy purchase requests
              </p>
            </div>

            {error && (
              <div className="mb-4 p-3 bg-red-100 border border-red-200 text-red-700 rounded-lg text-sm">
                {error}
              </div>
            )}

            {isLoading ? (
              <div className="flex justify-center items-center py-10">
                <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-teal-500"></div>
              </div>
            ) : requests.length === 0 ? (
              <div className="text-center py-10 text-gray-500">
                <p>No pending requests at the moment.</p>
                <button
                  onClick={fetchRequests}
                  className="mt-4 px-4 py-2 bg-gray-200 rounded-lg hover:bg-gray-300 text-gray-700 text-sm"
                >
                  Refresh Requests
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                {requests.map((request) => (
                  <motion.div
                    key={request.id}
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    className="bg-white/30 p-4 rounded-lg"
                  >
                    <div className="flex justify-between items-start">
                      <div>
                        <h3 className="font-medium text-gray-800">
                          Request from {request.buyer}
                        </h3>
                        <p className="text-sm text-gray-600 mt-1">
                          Requested: {request.requested_kwh} kWh at ₹{request.price_per_kwh}/kWh
                        </p>
                        <p className="text-sm text-gray-500 mt-1">
                          Total value: ₹{(request.requested_kwh * request.price_per_kwh).toFixed(2)}
                        </p>
                        <p className="text-xs text-gray-500 mt-1">
                          Requested on: {formatDate(request.timestamp)}
                        </p>
                        
                        {/* Estimated credits to be earned */}
                        <p className="text-xs text-green-600 mt-1 font-medium">
                          Will earn approximately {Math.round(request.requested_kwh * 0.9 * 0.2)} carbon credits
                        </p>
                      </div>
                      
                      <div className="flex space-x-2">
                        <button
                          onClick={() => handleRequestAction(request.id, 'accept')}
                          disabled={isProcessing}
                          className={`flex items-center px-3 py-1.5 bg-green-500 text-white rounded hover:bg-green-600 transition-colors ${
                            isProcessing && processingId === request.id ? 'opacity-50 cursor-not-allowed' : ''
                          }`}
                        >
                          <CheckCircleIcon className="h-4 w-4 mr-1" />
                          Accept
                        </button>
                        
                        <button
                          onClick={() => handleRequestAction(request.id, 'reject')}
                          disabled={isProcessing}
                          className={`flex items-center px-3 py-1.5 bg-red-500 text-white rounded hover:bg-red-600 transition-colors ${
                            isProcessing && processingId === request.id ? 'opacity-50 cursor-not-allowed' : ''
                          }`}
                        >
                          <XCircleIcon className="h-4 w-4 mr-1" />
                          Reject
                        </button>
                      </div>
                    </div>
                    
                    {/* Original offer details */}
                    <div className="mt-3 p-2 bg-white/30 rounded text-sm">
                      <p className="text-gray-700">
                        From your offer: {request.original_amount_kwh} kWh at ₹{request.price_per_kwh}/kWh
                      </p>
                      {request.requested_kwh < request.original_amount_kwh && (
                        <p className="text-gray-600 text-xs mt-1">
                          {request.original_amount_kwh - request.requested_kwh} kWh will remain in your offer after this trade
                        </p>
                      )}
                    </div>
                  </motion.div>
                ))}
              </div>
            )}

            <div className="flex justify-between items-center mt-6">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800"
              >
                Close
              </button>
              <button
                onClick={fetchRequests}
                disabled={isLoading}
                className="px-4 py-2 bg-gray-200 rounded-lg hover:bg-gray-300 text-gray-700 text-sm"
              >
                {isLoading ? 'Refreshing...' : 'Refresh Requests'}
              </button>
            </div>
            
            {/* Success Toast */}
            <Toast
              message={toast.message}
              type={toast.type}
              isVisible={toast.isVisible}
              onClose={() => setToast(prev => ({ ...prev, isVisible: false }))}
            />
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default SellerRequestsPanel;