import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

const MapGrid = ({ nodes = {}, trades = [], isLoading = false }) => {
  // Node positions in SVG coordinates (x, y)
  const nodePositions = {
    HomeA: { x: 80, y: 80 },
    HomeB: { x: 220, y: 120 },
    HomeC: { x: 150, y: 220 },
    Shop1: { x: 300, y: 200 },
    EVStation: { x: 350, y: 80 }
  };

  // State for active trade animations
  const [activeTradeArcs, setActiveTradeArcs] = useState([]);
  
  // Update active trade arcs when trades change
  useEffect(() => {
    // Filter only verified trades or trades without verification status (for backward compatibility)
    const verifiedTrades = trades.filter(trade => trade.verified !== false);
    
    // Get the 3 most recent trades for animation
    const recentTrades = verifiedTrades.slice(0, 3);
    
    setActiveTradeArcs(recentTrades.map(trade => ({
      id: trade.id || trade.trade_id,
      seller: trade.seller,
      buyer: trade.buyer,
      amount: trade.kwh || trade.amount_kwh,
      timestamp: Date.now() // Used for animation key
    })));
  }, [trades]);

  // Get node status class based on surplus/deficit
  const getNodeStatusClass = (node) => {
    if (!node) return 'bg-gray-400';
    
    const surplus = node.surplus_kwh;
    if (surplus > 0.1) return 'bg-green-500';
    if (surplus < -0.1) return 'bg-red-500';
    return 'bg-yellow-500';
  };
  
  // Generate path for trade arc
  const generateArcPath = (startNode, endNode) => {
    const start = nodePositions[startNode];
    const end = nodePositions[endNode];
    
    if (!start || !end) return '';
    
    // Calculate control point for curve
    const midX = (start.x + end.x) / 2;
    const midY = (start.y + end.y) / 2;
    
    // Offset control point to create a curve
    const dx = end.x - start.x;
    const dy = end.y - start.y;
    const distance = Math.sqrt(dx * dx + dy * dy);
    
    // Perpendicular offset for control point
    const offsetX = -dy * 0.3;
    const offsetY = dx * 0.3;
    
    const controlX = midX + offsetX;
    const controlY = midY + offsetY;
    
    return `M ${start.x} ${start.y} Q ${controlX} ${controlY} ${end.x} ${end.y}`;
  };

  return (
    <div className="glass-card h-full overflow-hidden relative">
      <h2 className="p-4 font-semibold text-gray-800">Network Grid Map</h2>
      
      <div className="p-2">
        {isLoading ? (
          <div className="flex justify-center items-center h-64">
            <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-teal-500"></div>
          </div>
        ) : (
          <svg 
            viewBox="0 0 400 300" 
            className="w-full max-h-[350px]"
          >
            {/* Grid lines */}
            <g className="grid-lines opacity-20">
              {Array.from({ length: 8 }).map((_, i) => (
                <line
                  key={`h-line-${i}`}
                  x1="0"
                  y1={i * 40 + 20}
                  x2="400"
                  y2={i * 40 + 20}
                  stroke="#94a3b8"
                  strokeWidth="1"
                  strokeDasharray="4"
                />
              ))}
              {Array.from({ length: 10 }).map((_, i) => (
                <line
                  key={`v-line-${i}`}
                  x1={i * 40 + 20}
                  y1="0"
                  x2={i * 40 + 20}
                  y2="300"
                  stroke="#94a3b8"
                  strokeWidth="1"
                  strokeDasharray="4"
                />
              ))}
            </g>

            {/* Connection lines between nodes */}
            {Object.entries(nodePositions).map(([nodeId, pos], i) => 
              Object.entries(nodePositions).slice(i + 1).map(([targetId, targetPos]) => (
                <line
                  key={`${nodeId}-${targetId}`}
                  x1={pos.x}
                  y1={pos.y}
                  x2={targetPos.x}
                  y2={targetPos.y}
                  stroke="#cbd5e1"
                  strokeWidth="2"
                  strokeOpacity="0.4"
                />
              ))
            )}
            
            {/* Trade arcs - only for verified trades */}
            <AnimatePresence>
              {activeTradeArcs.map((trade, index) => {
                if (!nodePositions[trade.seller] || !nodePositions[trade.buyer]) return null;
                
                return (
                  <g key={`${trade.id}-${trade.timestamp}`}>
                    {/* Animated path */}
                    <motion.path
                      d={generateArcPath(trade.seller, trade.buyer)}
                      initial={{ pathLength: 0, opacity: 0 }}
                      animate={{ 
                        pathLength: 1, 
                        opacity: [0, 1, 1, 0.8, 0.6, 0.4, 0.2, 0],
                        transition: { 
                          pathLength: { duration: 1.5, ease: "easeInOut" },
                          opacity: { 
                            duration: 3, 
                            times: [0, 0.2, 0.4, 0.6, 0.7, 0.8, 0.9, 1] 
                          }
                        }
                      }}
                      exit={{ opacity: 0 }}
                      stroke="#10b981"
                      strokeWidth="3"
                      fill="none"
                      strokeLinecap="round"
                      strokeDasharray="0 1"
                    />
                    
                    {/* Energy packet */}
                    <motion.circle
                      initial={{ 
                        offsetDistance: "0%", 
                        opacity: 0,
                        scale: 0
                      }}
                      animate={{ 
                        offsetDistance: "100%", 
                        opacity: [0, 1, 1, 0],
                        scale: [0, 1.2, 1, 0],
                        transition: { 
                          duration: 1.5, 
                          ease: "easeInOut",
                          opacity: { 
                            duration: 1.5, 
                            times: [0, 0.1, 0.8, 1] 
                          },
                          scale: { 
                            duration: 1.5, 
                            times: [0, 0.2, 0.8, 1] 
                          }
                        }
                      }}
                      style={{
                        offsetPath: `path("${generateArcPath(trade.seller, trade.buyer)}")`,
                        offsetRotate: "auto"
                      }}
                      r="6"
                      fill="#10b981"
                    />
                    
                    {/* Amount label */}
                    <motion.g
                      initial={{ opacity: 0, scale: 0 }}
                      animate={{ 
                        opacity: [0, 1, 1, 0],
                        scale: [0, 1, 1, 0],
                        transition: { 
                          duration: 2, 
                          times: [0, 0.2, 0.8, 1] 
                        }
                      }}
                    >
                      {/* Position the label at the midpoint of the arc */}
                      {(() => {
                        const start = nodePositions[trade.seller];
                        const end = nodePositions[trade.buyer];
                        const midX = (start.x + end.x) / 2;
                        const midY = (start.y + end.y) / 2;
                        
                        // Offset to avoid overlapping with the arc
                        const dx = end.x - start.x;
                        const dy = end.y - start.y;
                        const offsetX = -dy * 0.15;
                        const offsetY = dx * 0.15;
                        
                        return (
                          <>
                            <rect
                              x={midX + offsetX - 20}
                              y={midY + offsetY - 12}
                              width="40"
                              height="24"
                              rx="4"
                              fill="white"
                              stroke="#10b981"
                              strokeWidth="1"
                            />
                            <text
                              x={midX + offsetX}
                              y={midY + offsetY + 4}
                              textAnchor="middle"
                              className="text-xs font-semibold fill-green-700"
                            >
                              {typeof trade.amount === 'string' ? trade.amount : trade.amount?.toFixed(1) || '0'} kWh
                            </text>
                          </>
                        );
                      })()}
                    </motion.g>
                  </g>
                );
              })}
            </AnimatePresence>

            {/* Nodes */}
            {Object.entries(nodePositions).map(([nodeId, pos]) => {
              const node = nodes[nodeId];
              const statusClass = getNodeStatusClass(node);
              const surplus = node?.surplus_kwh || 0;
              const statusText = surplus > 0 ? 
                `+${surplus.toFixed(2)}` : surplus.toFixed(2);
              
              return (
                <g key={nodeId} className="cursor-pointer">
                  {/* Node circle */}
                  <circle
                    cx={pos.x}
                    cy={pos.y}
                    r="20"
                    className="fill-white stroke-2 stroke-gray-300"
                  />
                  
                  {/* Status indicator */}
                  <circle
                    cx={pos.x + 15}
                    cy={pos.y - 15}
                    r="8"
                    className={statusClass}
                    stroke="white"
                    strokeWidth="2"
                  />
                  
                  {/* Node label */}
                  <text
                    x={pos.x}
                    y={pos.y + 2}
                    textAnchor="middle"
                    className="text-xs font-medium fill-gray-700"
                  >
                    {nodeId}
                  </text>
                  
                  {/* Surplus/deficit badge */}
                  <g>
                    <rect
                      x={pos.x - 22}
                      y={pos.y + 25}
                      width="45"
                      height="20"
                      rx="4"
                      fill={surplus > 0 ? '#dcfce7' : surplus < 0 ? '#fee2e2' : '#f3f4f6'}
                      stroke={surplus > 0 ? '#22c55e' : surplus < 0 ? '#ef4444' : '#d1d5db'}
                      strokeWidth="1"
                    />
                    <text
                      x={pos.x}
                      y={pos.y + 38}
                      textAnchor="middle"
                      className={`text-xs font-semibold ${
                        surplus > 0 ? 'fill-green-700' : 
                        surplus < 0 ? 'fill-red-700' : 'fill-gray-500'
                      }`}
                    >
                      {statusText}
                    </text>
                  </g>
                </g>
              );
            })}
          </svg>
        )}
      </div>
      
      {/* Legend */}
      <div className="px-4 pb-4 flex gap-4 text-xs">
        <div className="flex items-center">
          <div className="w-3 h-3 bg-green-500 rounded-full mr-1"></div>
          <span>Surplus</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-red-500 rounded-full mr-1"></div>
          <span>Deficit</span>
        </div>
        <div className="flex items-center">
          <div className="w-3 h-3 bg-yellow-500 rounded-full mr-1"></div>
          <span>Neutral</span>
        </div>
        <div className="flex items-center ml-auto">
          <div className="w-3 h-3 bg-emerald-500 rounded-full mr-1"></div>
          <span>Verified Trade Flow</span>
        </div>
      </div>
    </div>
  );
};

export default MapGrid;