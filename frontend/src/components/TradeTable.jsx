import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircleIcon } from '@heroicons/react/24/solid';

const TradeTable = ({ trades = [] }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString();
  };

  return (
    <div className="glass-card p-6 overflow-hidden">
      <h2 className="text-xl font-bold mb-4">Recent Trades</h2>
      
      {trades.length === 0 ? (
        <p className="text-gray-500">No trades yet. Click "Run Market" to simulate trades.</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-white/10">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Seller
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Buyer
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Amount (kWh)
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Price (₹/kWh)
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Timestamp
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-700 uppercase tracking-wider">
                  Verified
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200/30">
              {trades.map((trade, index) => (
                <motion.tr 
                  key={trade.id || trade.trade_id}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.05 }}
                  className="hover:bg-white/10"
                >
                  <td className="px-4 py-3 whitespace-nowrap text-sm font-medium text-green-500">
                    {trade.seller}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-red-400">
                    {trade.buyer}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm">
                    {typeof trade.kwh === 'string' ? trade.kwh : trade.amount_kwh?.toFixed(2) || '0.00'}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm">
                    ₹{trade.price || trade.price_per_kwh}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-500">
                    {formatDate(trade.timestamp)}
                  </td>
                  <td className="px-4 py-3 whitespace-nowrap text-sm">
                    <div className="relative group">
                      {trade.verified ? (
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                          <CheckCircleIcon className="w-4 h-4 mr-1" />
                          Verified
                        </span>
                      ) : (
                        <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                          Pending
                        </span>
                      )}
                      
                      {/* Tooltip */}
                      {trade.verified && (
                        <motion.div 
                          className="absolute z-10 invisible group-hover:visible bg-gray-900 text-white text-xs rounded py-1 px-2 -mt-1 left-full ml-2 w-40"
                          initial={{ opacity: 0, x: -5 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ duration: 0.2 }}
                        >
                          Verified by {trade.verified_by || 'KSEB Admin'}
                          <div className="absolute left-0 top-1/2 transform -translate-x-1 -translate-y-1/2 border-solid border-r-gray-900 border-r-8 border-y-transparent border-y-8 border-l-0"></div>
                        </motion.div>
                      )}
                    </div>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default TradeTable;