# Energy simulator module that generates deterministic energy generation/consumption data
# for a set of microgrid nodes

import datetime
import logging
import math
import random
from typing import Dict, List, Tuple

# Configure logger
logger = logging.getLogger(__name__)

# Define node parameters with base generation and consumption values
NODES = {
    "HomeA": {"base_generation_kwh": 4.5, "base_consumption_kwh": 3.2},
    "HomeB": {"base_generation_kwh": 3.8, "base_consumption_kwh": 5.1},
    "HomeC": {"base_generation_kwh": 6.2, "base_consumption_kwh": 4.8},
    "Shop1": {"base_generation_kwh": 2.5, "base_consumption_kwh": 7.5},
    "EVStation": {"base_generation_kwh": 1.2, "base_consumption_kwh": 6.8},
}

# Constants for simulation
HOUR_FACTORS = {  # Factors to adjust generation/consumption by hour
    "generation": [
        0.1, 0.05, 0.02, 0.01, 0.05, 0.15,  # 0-5 AM
        0.3, 0.5, 0.7, 0.85, 0.95, 1.0,     # 6-11 AM
        1.0, 0.98, 0.95, 0.9, 0.8, 0.6,     # 12-5 PM
        0.4, 0.25, 0.15, 0.1, 0.08, 0.05    # 6-11 PM
    ],
    "consumption": [
        0.3, 0.2, 0.15, 0.1, 0.15, 0.25,    # 0-5 AM
        0.4, 0.6, 0.75, 0.8, 0.85, 0.9,     # 6-11 AM
        0.95, 1.0, 0.95, 0.9, 0.95, 1.0,    # 12-5 PM
        1.0, 0.9, 0.8, 0.7, 0.5, 0.4        # 6-11 PM
    ]
}

# Anomaly types
ANOMALY_TYPES = [
    ("generation", 5.0),  # High generation (5x normal)
    ("generation", 0.1),  # Low generation (0.1x normal)
    ("consumption", 5.0), # High consumption (5x normal)
    ("consumption", 0.1)  # Low consumption (0.1x normal)
]

class EnergySimulator:
    """
    Energy simulator that generates deterministic data for microgrid nodes
    """
    # Make NODES available as a class attribute for access in routes
    NODES = NODES
    
    def __init__(self, seed: int = 42):
        """
        Initialize the simulator with a specific seed for deterministic results
        
        Args:
            seed: Random seed for deterministic generation
        """
        self.seed = seed
        self.random = random.Random(seed)
        self.tick_count = 0
        self.start_time = datetime.datetime.now(datetime.timezone.utc)
        logger.info(f"Initialized Energy Simulator with seed {seed}")
        
    def _calculate_values(self, node_name: str, timestamp: datetime.datetime) -> Tuple[float, float]:
        """
        Calculate generation and consumption values for a node at a specific time
        
        Args:
            node_name: Name of the node
            timestamp: Datetime for the calculation
            
        Returns:
            Tuple of (generation_kwh, consumption_kwh)
        """
        node = NODES[node_name]
        base_gen = node["base_generation_kwh"]
        base_con = node["base_consumption_kwh"]
        
        # Apply time-of-day factor
        hour = timestamp.hour
        gen_factor = HOUR_FACTORS["generation"][hour]
        con_factor = HOUR_FACTORS["consumption"][hour]
        
        # Apply some randomness (±20%)
        gen_random = 0.8 + (self.random.random() * 0.4)  # 0.8 to 1.2
        con_random = 0.8 + (self.random.random() * 0.4)  # 0.8 to 1.2
        
        # Calculate values
        generation = base_gen * gen_factor * gen_random
        consumption = base_con * con_factor * con_random
        
        return generation, consumption
    
    def _apply_anomaly(self, node_name: str, generation: float, consumption: float) -> Tuple[float, float]:
        """
        Apply an anomaly to generation or consumption
        
        Args:
            node_name: Name of the node
            generation: Current generation value
            consumption: Current consumption value
            
        Returns:
            Tuple of (modified_generation, modified_consumption)
        """
        anomaly_type, factor = self.random.choice(ANOMALY_TYPES)
        
        if anomaly_type == "generation":
            generation *= factor
            logger.info(f"Anomaly applied to {node_name}: generation factor {factor:.1f}")
        else:  # consumption
            consumption *= factor
            logger.info(f"Anomaly applied to {node_name}: consumption factor {factor:.1f}")
            
        return generation, consumption
    
    def step_simulation(self) -> List[Dict]:
        """
        Advance the simulation by one tick and return the latest snapshot
        
        Returns:
            List of dictionaries with node data
        """
        self.tick_count += 1
        current_time = self.start_time + datetime.timedelta(minutes=15 * self.tick_count)
        timestamp_iso = current_time.isoformat()
        
        # Determine if this tick has an anomaly
        has_anomaly = (self.tick_count % 5 == 0)
        anomaly_node = None
        if has_anomaly:
            anomaly_node = self.random.choice(list(NODES.keys()))
            logger.info(f"Tick {self.tick_count}: Anomaly scheduled for node {anomaly_node}")
        
        snapshots = []
        
        for node_name in NODES:
            generation, consumption = self._calculate_values(node_name, current_time)
            
            # Apply anomaly if this is the selected node
            if has_anomaly and node_name == anomaly_node:
                generation, consumption = self._apply_anomaly(node_name, generation, consumption)
            
            # Calculate values with consistent rounding
            generation_rounded = round(generation, 2)
            consumption_rounded = round(consumption, 2)
            
            # Calculate surplus using rounded values to ensure consistency in tests
            surplus_rounded = round(generation_rounded - consumption_rounded, 2)
            
            snapshots.append({
                "timestamp": timestamp_iso,
                "node": node_name,
                "generation_kwh": generation_rounded,
                "consumption_kwh": consumption_rounded,
                "surplus_kwh": surplus_rounded
            })
        
        logger.info(f"Simulation step {self.tick_count} completed at {timestamp_iso}")
        return snapshots

# Create a singleton instance with the default seed
simulator = EnergySimulator()
