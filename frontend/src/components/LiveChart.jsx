import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  Area,
  AreaChart,
  ReferenceLine,
} from 'recharts';
import { ArrowPathIcon } from '@heroicons/react/24/outline';

/**
 * Live chart component for visualizing energy generation and consumption data
 */
const LiveChart = ({ data = [], priceHistory = [], isLoading = false }) => {
  // State for chart configuration
  const [selectedNode, setSelectedNode] = useState('all');
  const [chartType, setChartType] = useState('line');
  
  // Extract nodes from data
  const availableNodes = [...new Set(data.map(item => item.node))];
  
  // Process data based on selected node
  const processedData = React.useMemo(() => {
    if (!data.length) return [];
    
    if (selectedNode === 'all') {
      // Group data by timestamp and sum generation/consumption
      const groupedByTimestamp = data.reduce((acc, item) => {
        const existing = acc.find(x => x.timestamp === item.timestamp);
        
        if (existing) {
          existing.generation_kwh += item.generation_kwh || 0;
          existing.consumption_kwh += item.consumption_kwh || 0;
          existing.surplus_kwh += item.surplus_kwh || 0;
        } else {
          acc.push({
            timestamp: item.timestamp,
            generation_kwh: item.generation_kwh || 0,
            consumption_kwh: item.consumption_kwh || 0,
            surplus_kwh: item.surplus_kwh || 0,
          });
        }
        
        return acc;
      }, []);
      
      // Sort by timestamp
      return groupedByTimestamp.sort((a, b) => 
        new Date(a.timestamp) - new Date(b.timestamp)
      ).slice(-20); // Last 20 data points
    } else {
      // Filter data for selected node
      return data
        .filter(item => item.node === selectedNode)
        .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp))
        .slice(-20); // Last 20 data points
    }
  }, [data, selectedNode]);
  
  // Format timestamp for display
  const formatTimestamp = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };
  
  // Switch to show all nodes if the selected node is no longer available
  useEffect(() => {
    if (selectedNode !== 'all' && !availableNodes.includes(selectedNode)) {
      setSelectedNode('all');
    }
  }, [availableNodes, selectedNode]);

  return (
    <motion.div
      className="glass-card h-full flex flex-col"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <div className="flex items-center justify-between p-4">
        <h2 className="font-semibold text-gray-800">Energy Flow</h2>
        
        <div className="flex items-center space-x-2">
          {/* Node selector */}
          <select
            value={selectedNode}
            onChange={(e) => setSelectedNode(e.target.value)}
            className="text-sm bg-white/70 border border-gray-300 rounded-md p-1"
            disabled={isLoading || !availableNodes.length}
          >
            <option value="all">All Nodes</option>
            {availableNodes.map(node => (
              <option key={node} value={node}>{node}</option>
            ))}
          </select>
          
          {/* Chart type toggle */}
          <div className="flex text-xs bg-white/70 rounded-md overflow-hidden border border-gray-300">
            <button
              className={`px-2 py-1 ${chartType === 'line' ? 'bg-indigo-500 text-white' : 'text-gray-700'}`}
              onClick={() => setChartType('line')}
            >
              Line
            </button>
            <button
              className={`px-2 py-1 ${chartType === 'area' ? 'bg-indigo-500 text-white' : 'text-gray-700'}`}
              onClick={() => setChartType('area')}
            >
              Area
            </button>
          </div>
          
          {/* Reload button */}
          <button 
            className="p-1 rounded-md hover:bg-gray-200/50"
            disabled={isLoading}
          >
            <ArrowPathIcon className={`w-4 h-4 ${isLoading ? 'animate-spin text-indigo-500' : 'text-gray-500'}`} />
          </button>
        </div>
      </div>
      
      {/* Main chart */}
      <div className="flex-1 p-2">
        {isLoading && !processedData.length ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-teal-500"></div>
          </div>
        ) : (
          <ResponsiveContainer width="100%" height={250}>
            {chartType === 'line' ? (
              <LineChart
                data={processedData}
                margin={{ top: 5, right: 20, left: 0, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis 
                  dataKey="timestamp" 
                  tickFormatter={formatTimestamp} 
                  tick={{ fontSize: 10 }}
                />
                <YAxis yAxisId="left" orientation="left" tick={{ fontSize: 10 }} />
                <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 10 }} />
                <Tooltip 
                  formatter={(value) => [`${value.toFixed(2)} kWh`]} 
                  labelFormatter={formatTimestamp}
                />
                <Legend />
                <Line 
                  yAxisId="left"
                  type="monotone" 
                  dataKey="generation_kwh" 
                  stroke="#10b981" 
                  strokeWidth={2}
                  name="Generation"
                  dot={{ r: 2 }}
                  activeDot={{ r: 5 }}
                />
                <Line 
                  yAxisId="left"
                  type="monotone" 
                  dataKey="consumption_kwh" 
                  stroke="#ef4444" 
                  strokeWidth={2}
                  name="Consumption"
                  dot={{ r: 2 }}
                  activeDot={{ r: 5 }}
                />
                <Line
                  yAxisId="right"
                  type="monotone"
                  dataKey="surplus_kwh"
                  stroke="#6366f1"
                  strokeWidth={2}
                  strokeDasharray="3 3"
                  name="Surplus/Deficit"
                />
                <ReferenceLine y={0} stroke="#94a3b8" />
              </LineChart>
            ) : (
              <AreaChart
                data={processedData}
                margin={{ top: 5, right: 20, left: 0, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                <XAxis 
                  dataKey="timestamp" 
                  tickFormatter={formatTimestamp}
                  tick={{ fontSize: 10 }}
                />
                <YAxis tick={{ fontSize: 10 }} />
                <Tooltip 
                  formatter={(value) => [`${value.toFixed(2)} kWh`]} 
                  labelFormatter={formatTimestamp}
                />
                <Legend />
                <Area
                  type="monotone"
                  dataKey="generation_kwh"
                  stroke="#10b981"
                  fill="#10b98180"
                  strokeWidth={2}
                  name="Generation"
                />
                <Area
                  type="monotone"
                  dataKey="consumption_kwh"
                  stroke="#ef4444"
                  fill="#ef444480"
                  strokeWidth={2}
                  name="Consumption"
                />
              </AreaChart>
            )}
          </ResponsiveContainer>
        )}
      </div>
      
      {/* Price trend sparkline */}
      {priceHistory.length > 0 && (
        <div className="p-3">
          <div className="text-xs text-gray-600 mb-1 font-medium">
            Energy Price Trend (₹/kWh)
          </div>
          <div className="h-24">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={priceHistory}
                margin={{ top: 0, right: 0, left: 0, bottom: 0 }}
              >
                <XAxis 
                  dataKey="timestamp" 
                  tick={false}
                  axisLine={false}
                  hide
                />
                <YAxis 
                  domain={['dataMin - 1', 'dataMax + 1']} 
                  hide 
                />
                <Area
                  type="monotone"
                  dataKey="price"
                  stroke="#6366f1"
                  fill="url(#priceGradient)"
                  strokeWidth={2}
                />
                <defs>
                  <linearGradient id="priceGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6366f180" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#6366f180" stopOpacity={0.1}/>
                  </linearGradient>
                </defs>
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </motion.div>
  );
};

export default LiveChart;
