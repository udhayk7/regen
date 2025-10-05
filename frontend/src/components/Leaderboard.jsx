import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  Cell, LabelList 
} from 'recharts';

const Leaderboard = () => {
  const [leaderboardData, setLeaderboardData] = useState({
    top_sellers: [],
    green_efficiency: []
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('sellers'); // 'sellers' or 'green'

  useEffect(() => {
    fetchLeaderboardData();
    
    // Set up polling interval
    const interval = setInterval(fetchLeaderboardData, 30000); // Every 30 seconds
    
    return () => clearInterval(interval);
  }, []);

  const fetchLeaderboardData = async () => {
    setIsLoading(true);
    setError('');
    
    try {
      const response = await axios.get(
        `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/marketplace/leaderboard`
      );
      
      if (response.status === 200) {
        setLeaderboardData(response.data);
      }
    } catch (err) {
      setError('Failed to fetch leaderboard data');
      console.error('Error fetching leaderboard data:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const getMedalEmoji = (index) => {
    if (index === 0) return '🥇';
    if (index === 1) return '🥈';
    if (index === 2) return '🥉';
    return '';
  };

  const getBarColor = (index) => {
    const colors = ['#FFD700', '#C0C0C0', '#CD7F32', '#10B981', '#3B82F6', '#8B5CF6', '#EC4899'];
    return index < colors.length ? colors[index] : '#CBD5E1';
  };

  // Get badge for special achievements
  const getBadge = (user, index, type) => {
    if (type === 'seller' && index === 0) {
      return (
        <span className="ml-2 px-1.5 py-0.5 bg-yellow-100 text-yellow-800 text-xs rounded-full flex items-center">
          ⚡ Power Trader
        </span>
      );
    }
    
    if (type === 'green' && index === 0) {
      return (
        <span className="ml-2 px-1.5 py-0.5 bg-green-100 text-green-800 text-xs rounded-full flex items-center">
          🌿 Green Efficient
        </span>
      );
    }
    
    return null;
  };

  const renderTopSellersChart = () => {
    if (leaderboardData.top_sellers.length === 0) return null;

    const chartData = leaderboardData.top_sellers.slice(0, 5).map(seller => ({
      name: seller.user,
      value: seller.total_kwh_sold
    }));

    return (
      <ResponsiveContainer width="100%" height={200}>
        <BarChart
          data={chartData}
          margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
          layout="vertical"
        >
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis type="number" hide />
          <YAxis 
            type="category" 
            dataKey="name" 
            width={80}
            tick={{ fontSize: 12 }}
          />
          <Tooltip 
            formatter={(value) => [`${value.toFixed(2)} kWh`, 'Energy Sold']}
            labelFormatter={(name) => `Seller: ${name}`}
          />
          <Bar 
            dataKey="value" 
            name="Energy Sold"
            radius={[0, 4, 4, 0]}
            animationDuration={1500}
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={getBarColor(index)} />
            ))}
            <LabelList 
              dataKey="value" 
              position="right" 
              formatter={(value) => `${value.toFixed(2)} kWh`}
              style={{ fill: '#374151', fontSize: '12px', fontWeight: 'bold' }}
            />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const renderGreenEfficiencyChart = () => {
    if (leaderboardData.green_efficiency.length === 0) return null;

    const chartData = leaderboardData.green_efficiency.slice(0, 5).map(user => ({
      name: user.user,
      value: user.co2_saved
    }));

    return (
      <ResponsiveContainer width="100%" height={200}>
        <BarChart
          data={chartData}
          margin={{ top: 20, right: 30, left: 20, bottom: 5 }}
          layout="vertical"
        >
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis type="number" hide />
          <YAxis 
            type="category" 
            dataKey="name" 
            width={80}
            tick={{ fontSize: 12 }}
          />
          <Tooltip 
            formatter={(value) => [`${value.toFixed(2)} kg`, 'CO₂ Saved']}
            labelFormatter={(name) => `User: ${name}`}
          />
          <Bar 
            dataKey="value" 
            name="CO₂ Saved"
            radius={[0, 4, 4, 0]}
            animationDuration={1500}
          >
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={getBarColor(index)} />
            ))}
            <LabelList 
              dataKey="value" 
              position="right" 
              formatter={(value) => `${value.toFixed(2)} kg`}
              style={{ fill: '#374151', fontSize: '12px', fontWeight: 'bold' }}
            />
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    );
  };

  const renderTopSellers = () => {
    if (leaderboardData.top_sellers.length === 0) {
      return (
        <div className="text-center py-6 text-gray-500">
          <p>No trading activity yet</p>
        </div>
      );
    }

    return (
      <div className="overflow-hidden">
        {renderTopSellersChart()}
        <ul className="divide-y divide-gray-200/30 mt-4">
          {leaderboardData.top_sellers.map((seller, index) => (
            <motion.li
              key={seller.user}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="py-3 flex items-center justify-between"
            >
              <div className="flex items-center">
                <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
                  index === 0 ? 'bg-yellow-400' : 
                  index === 1 ? 'bg-gray-300' : 
                  index === 2 ? 'bg-amber-600' : 'bg-gray-200'
                } text-white font-bold mr-3`}>
                  {index < 3 ? getMedalEmoji(index) : index + 1}
                </div>
                <div className="flex items-center">
                  <span className="font-medium">{seller.user}</span>
                  {getBadge(seller, index, 'seller')}
                </div>
              </div>
              <div className="text-right">
                <div className="font-semibold">{seller.total_kwh_sold.toFixed(2)} kWh</div>
                <div className="text-xs text-gray-500">₹{seller.total_earnings?.toFixed(2) || 0} earned</div>
              </div>
            </motion.li>
          ))}
        </ul>
      </div>
    );
  };

  const renderGreenEfficiency = () => {
    if (leaderboardData.green_efficiency.length === 0) {
      return (
        <div className="text-center py-6 text-gray-500">
          <p>No carbon saving activity yet</p>
        </div>
      );
    }

    return (
      <div className="overflow-hidden">
        {renderGreenEfficiencyChart()}
        <ul className="divide-y divide-gray-200/30 mt-4">
          {leaderboardData.green_efficiency.map((user, index) => (
            <motion.li
              key={user.user}
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
              className="py-3 flex items-center justify-between"
            >
              <div className="flex items-center">
                <div className={`w-6 h-6 rounded-full flex items-center justify-center ${
                  index === 0 ? 'bg-green-500' : 
                  index === 1 ? 'bg-green-400' : 
                  index === 2 ? 'bg-green-300' : 'bg-green-200'
                } text-white font-bold mr-3`}>
                  {index < 3 ? getMedalEmoji(index) : index + 1}
                </div>
                <div className="flex items-center">
                  <span className="font-medium">{user.user}</span>
                  {getBadge(user, index, 'green')}
                </div>
              </div>
              <div className="text-right">
                <div className="font-semibold">{user.co2_saved.toFixed(2)} kg CO₂</div>
                <div className="text-xs text-gray-500">
                  Efficiency: {user.efficiency_score || 0.9} kg/kWh
                </div>
              </div>
            </motion.li>
          ))}
        </ul>
      </div>
    );
  };

  return (
    <div className="glass-card h-full overflow-hidden flex flex-col">
      <div className="p-4 border-b border-gray-200/30">
        <h2 className="text-lg font-semibold text-gray-800">Leaderboard</h2>
      </div>

      {/* Tab Navigation */}
      <div className="flex border-b border-gray-200/30">
        <button
          className={`flex-1 py-2 text-sm font-medium ${
            activeTab === 'sellers' 
              ? 'text-teal-600 border-b-2 border-teal-500' 
              : 'text-gray-500 hover:text-gray-700'
          }`}
          onClick={() => setActiveTab('sellers')}
        >
          Top Sellers
        </button>
        <button
          className={`flex-1 py-2 text-sm font-medium ${
            activeTab === 'green' 
              ? 'text-green-600 border-b-2 border-green-500' 
              : 'text-gray-500 hover:text-gray-700'
          }`}
          onClick={() => setActiveTab('green')}
        >
          Green Efficiency
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {error && (
          <div className="mb-4 p-2 bg-red-100 border border-red-200 text-red-700 rounded-lg text-sm">
            {error}
          </div>
        )}

        {isLoading ? (
          <div className="flex justify-center items-center py-10">
            <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-teal-500"></div>
          </div>
        ) : (
          <div className="h-full">
            {activeTab === 'sellers' ? renderTopSellers() : renderGreenEfficiency()}
          </div>
        )}
      </div>

      {/* Footer with refresh button */}
      <div className="p-3 border-t border-gray-200/30 flex justify-end">
        <button
          onClick={fetchLeaderboardData}
          disabled={isLoading}
          className="text-xs text-gray-500 hover:text-gray-700 flex items-center"
        >
          <svg className="w-3 h-3 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          Refresh
        </button>
      </div>
    </div>
  );
};

export default Leaderboard;