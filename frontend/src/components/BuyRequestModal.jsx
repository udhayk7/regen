import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';

const BuyRequestModal = ({ isOpen, onClose, onSuccess }) => {
  const [offers, setOffers] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isRequesting, setIsRequesting] = useState(false);
  const [error, setError] = useState('');
  const [selectedOffer, setSelectedOffer] = useState(null);
  const [requestedKwh, setRequestedKwh] = useState('');
  
  const { user } = useAuth();

  // Fetch available offers when modal opens
  useEffect(() => {
    if (isOpen) {
      fetchOffers();
    }
  }, [isOpen]);

  const fetchOffers = async () => {
    setIsLoading(true);
    setError('');
    
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/offers`
      );
      
      if (response.status === 200) {
        setOffers(response.data);
      }
    } catch (err) {
      setError('Failed to fetch available offers. Please try again.');
      console.error('Error fetching offers:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectOffer = (offer) => {
    setSelectedOffer(offer);
    setRequestedKwh(offer.amount_kwh.toString());
  };

  const handleBackToOffers = () => {
    setSelectedOffer(null);
    setRequestedKwh('');
    setError('');
  };

  const handleSubmitRequest = async (e) => {
    e.preventDefault();
    setIsRequesting(true);
    setError('');
    
    const kwh = parseFloat(requestedKwh);
    
    // Validate input
    if (isNaN(kwh) || kwh <= 0) {
      setError('Please enter a valid amount greater than 0');
      setIsRequesting(false);
      return;
    }
    
    if (kwh > selectedOffer.amount_kwh) {
      setError(`Cannot request more than the available amount (${selectedOffer.amount_kwh} kWh)`);
      setIsRequesting(false);
      return;
    }
    
    try {
      const response = await axios.post(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/request`,
        {
          buyer: user.username,
          offer_id: selectedOffer.id,
          requested_kwh: kwh
        }
      );
      
      if (response.status === 200) {
        onSuccess && onSuccess({
          seller: selectedOffer.seller,
          amount_kwh: kwh,
          price_per_kwh: selectedOffer.price_per_kwh,
          request_id: response.data.id
        });
        onClose();
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit request. Please try again.');
      console.error('Error submitting request:', err);
    } finally {
      setIsRequesting(false);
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
            {selectedOffer ? (
              // Request form for selected offer
              <>
                <div className="text-center mb-6">
                  <h2 className="text-2xl font-bold bg-gradient-to-r from-teal-500 via-emerald-500 to-indigo-600 bg-clip-text text-transparent">
                    Request to Buy Energy
                  </h2>
                  <p className="text-sm text-gray-600 mt-1">
                    From seller: {selectedOffer.seller}
                  </p>
                </div>

                {error && (
                  <div className="mb-4 p-3 bg-red-100 border border-red-200 text-red-700 rounded-lg text-sm">
                    {error}
                  </div>
                )}

                <div className="mb-4 p-4 bg-white/20 rounded-lg">
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-gray-600">Available Amount</p>
                      <p className="text-lg font-semibold">{selectedOffer.amount_kwh} kWh</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Price per kWh</p>
                      <p className="text-lg font-semibold">₹{selectedOffer.price_per_kwh}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Listed on</p>
                      <p className="text-lg font-semibold">{formatDate(selectedOffer.timestamp)}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-600">Maximum Cost</p>
                      <p className="text-lg font-semibold">₹{(selectedOffer.amount_kwh * selectedOffer.price_per_kwh).toFixed(2)}</p>
                    </div>
                  </div>
                </div>

                <form onSubmit={handleSubmitRequest}>
                  <div className="mb-4">
                    <label htmlFor="requestedKwh" className="block text-sm font-medium text-gray-700 mb-1">
                      How much energy do you want to request?
                    </label>
                    <input
                      id="requestedKwh"
                      type="number"
                      min="0.1"
                      step="0.1"
                      max={selectedOffer.amount_kwh}
                      value={requestedKwh}
                      onChange={(e) => setRequestedKwh(e.target.value)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-teal-500"
                      placeholder={`Enter amount (max ${selectedOffer.amount_kwh} kWh)`}
                      required
                    />
                    
                    {requestedKwh && !isNaN(parseFloat(requestedKwh)) && (
                      <div className="mt-2 p-2 bg-teal-50 border border-teal-200 rounded-lg">
                        <p className="text-sm text-teal-700">
                          Total cost: ₹{(parseFloat(requestedKwh) * selectedOffer.price_per_kwh).toFixed(2)}
                        </p>
                      </div>
                    )}
                  </div>

                  <div className="flex justify-between items-center mt-6">
                    <button
                      type="button"
                      onClick={handleBackToOffers}
                      className="px-4 py-2 text-sm text-gray-600 hover:text-gray-800"
                    >
                      Back to Offers
                    </button>
                    <button
                      type="submit"
                      disabled={isRequesting}
                      className={`px-4 py-2 bg-gradient-to-r from-teal-500 to-emerald-600 text-white rounded-lg transition-all ${
                        isRequesting ? 'opacity-70 cursor-not-allowed' : 'hover:from-teal-600 hover:to-emerald-700'
                      }`}
                    >
                      {isRequesting ? 'Submitting Request...' : 'Submit Request'}
                    </button>
                  </div>
                </form>
              </>
            ) : (
              // List of available offers
              <>
                <div className="text-center mb-6">
                  <h2 className="text-2xl font-bold bg-gradient-to-r from-teal-500 via-emerald-500 to-indigo-600 bg-clip-text text-transparent">
                    Available Energy Offers
                  </h2>
                  <p className="text-sm text-gray-600 mt-1">
                    Select an offer to request energy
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
                ) : offers.length === 0 ? (
                  <div className="text-center py-10 text-gray-500">
                    <p>No energy offers available at the moment.</p>
                    <button
                      onClick={fetchOffers}
                      className="mt-4 px-4 py-2 bg-gray-200 rounded-lg hover:bg-gray-300 text-gray-700 text-sm"
                    >
                      Refresh Offers
                    </button>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Seller
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Amount (kWh)
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Price (₹/kWh)
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Total (₹)
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Listed
                          </th>
                          <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Action
                          </th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {offers.map((offer) => (
                          <motion.tr 
                            key={offer.id}
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            exit={{ opacity: 0 }}
                            whileHover={{ backgroundColor: 'rgba(236, 253, 245, 0.4)' }}
                          >
                            <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                              {offer.seller}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                              {offer.amount_kwh}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                              ₹{offer.price_per_kwh}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                              ₹{(offer.amount_kwh * offer.price_per_kwh).toFixed(2)}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                              {formatDate(offer.timestamp)}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                              <button
                                onClick={() => handleSelectOffer(offer)}
                                className="text-teal-600 hover:text-teal-900"
                              >
                                Request to Buy
                              </button>
                            </td>
                          </motion.tr>
                        ))}
                      </tbody>
                    </table>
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
                    onClick={fetchOffers}
                    disabled={isLoading}
                    className="px-4 py-2 bg-gray-200 rounded-lg hover:bg-gray-300 text-gray-700 text-sm"
                  >
                    {isLoading ? 'Refreshing...' : 'Refresh Offers'}
                  </button>
                </div>
              </>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default BuyRequestModal;
