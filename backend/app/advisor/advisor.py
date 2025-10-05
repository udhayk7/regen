# Trade advisor module for energy trading recommendations
# Uses machine learning to predict energy patterns and provide recommendations

import os
import logging
import numpy as np
import pandas as pd
import joblib
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone

from sklearn.linear_model import LinearRegression
from sklearn.exceptions import NotFittedError

from app.store import store

# Configure logger
logger = logging.getLogger(__name__)

# Constants for advisor
MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models"))
MIN_HISTORY_POINTS = 5  # Minimum data points needed for prediction
SURPLUS_THRESHOLD = 0.1  # Threshold for considering surplus
DEFICIT_THRESHOLD = -0.1  # Threshold for considering deficit

# Ensure model directory exists
os.makedirs(MODEL_DIR, exist_ok=True)

class TradeAdvisor:
    """
    Advisor that provides trading recommendations based on energy patterns
    """
    
    def __init__(self):
        """Initialize the trade advisor"""
        self.models: Dict[str, Any] = {}
        self.last_training_time: Dict[str, datetime] = {}
        
        # Try to load existing models
        self._load_models()
        
        logger.info(f"Trade Advisor initialized with {len(self.models)} existing models")
    
    def _get_model_path(self, node: str) -> str:
        """Get path for model file for a specific node"""
        return os.path.join(MODEL_DIR, f"{node}_model.joblib")
    
    def _load_models(self) -> None:
        """Load existing models from disk"""
        if not os.path.exists(MODEL_DIR):
            logger.warning(f"Model directory {MODEL_DIR} does not exist")
            return
            
        model_files = [f for f in os.listdir(MODEL_DIR) if f.endswith('_model.joblib')]
        
        for model_file in model_files:
            node = model_file.replace('_model.joblib', '')
            try:
                model_path = os.path.join(MODEL_DIR, model_file)
                self.models[node] = joblib.load(model_path)
                self.last_training_time[node] = datetime.now(timezone.utc)
                logger.info(f"Loaded model for node {node}")
            except Exception as e:
                logger.error(f"Error loading model for {node}: {str(e)}")
    
    def _save_model(self, node: str) -> None:
        """Save a node's model to disk"""
        if node in self.models:
            try:
                model_path = self._get_model_path(node)
                joblib.dump(self.models[node], model_path)
                logger.info(f"Saved model for node {node} to {model_path}")
            except Exception as e:
                logger.error(f"Error saving model for {node}: {str(e)}")
    
    def _prepare_training_data(self, node: str) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Prepare training data for model from node history
        
        Args:
            node: Name of the node
            
        Returns:
            Tuple of (features, targets) or (None, None) if insufficient data
        """
        # Get node history
        history = store.get_node_history(node)
        
        if len(history) < MIN_HISTORY_POINTS:
            logger.warning(f"Insufficient history for node {node}: {len(history)} points")
            return None, None
        
        # Use only the most recent data points
        history = history[-10:]  # Use last 10 data points at most
        
        # Extract features (time index) and targets (surplus)
        features = np.arange(len(history)).reshape(-1, 1)  # Time index as feature
        targets = np.array([snapshot['surplus_kwh'] for snapshot in history])
        
        return features, targets
    
    def _train_model(self, node: str) -> bool:
        """
        Train a prediction model for a specific node
        
        Args:
            node: Name of the node
            
        Returns:
            True if training was successful, False otherwise
        """
        features, targets = self._prepare_training_data(node)
        
        if features is None or targets is None:
            return False
        
        try:
            # Create and train a linear regression model
            model = LinearRegression()
            model.fit(features, targets)
            
            # Save the model
            self.models[node] = model
            self.last_training_time[node] = datetime.now(timezone.utc)
            self._save_model(node)
            
            logger.info(f"Trained model for node {node} with {len(features)} data points")
            return True
        except Exception as e:
            logger.error(f"Error training model for {node}: {str(e)}")
            return False
    
    def _predict_next_surplus(self, node: str) -> Optional[float]:
        """
        Predict the next surplus value for a node
        
        Args:
            node: Name of the node
            
        Returns:
            Predicted surplus value or None if prediction failed
        """
        # Check if model exists and try to train if it doesn't
        if node not in self.models:
            if not self._train_model(node):
                return self._calculate_moving_average(node)
        
        # Prepare prediction feature (next time step)
        history = store.get_node_history(node)
        next_time_step = np.array([[len(history)]])
        
        try:
            # Predict next surplus
            model = self.models[node]
            prediction = model.predict(next_time_step)[0]
            return round(float(prediction), 2)
        except (NotFittedError, Exception) as e:
            logger.error(f"Prediction error for node {node}: {str(e)}")
            return self._calculate_moving_average(node)
    
    def _calculate_moving_average(self, node: str) -> Optional[float]:
        """
        Calculate moving average of surplus as fallback prediction
        
        Args:
            node: Name of the node
            
        Returns:
            Moving average of recent surplus values or None if insufficient data
        """
        history = store.get_node_history(node)
        
        if len(history) < 3:  # Need at least 3 points for meaningful average
            logger.warning(f"Insufficient history for moving average for node {node}")
            
            # If we have at least one data point, return the last surplus
            if history:
                return history[-1]['surplus_kwh']
            return None
        
        # Calculate moving average of the last few points
        recent_history = history[-5:] if len(history) >= 5 else history
        surpluses = [snapshot['surplus_kwh'] for snapshot in recent_history]
        
        return round(sum(surpluses) / len(surpluses), 2)
    
    def _calculate_confidence(self, node: str, prediction: float) -> float:
        """
        Calculate confidence score for a prediction
        
        Args:
            node: Name of the node
            prediction: Predicted surplus value
            
        Returns:
            Confidence score between 0 and 1
        """
        history = store.get_node_history(node)
        
        if len(history) < 5:
            # Low confidence with limited data
            return 0.3
            
        # Calculate recent volatility
        recent = history[-5:]
        surpluses = [s['surplus_kwh'] for s in recent]
        volatility = np.std(surpluses)
        
        # Higher volatility means lower confidence
        base_confidence = 0.8
        if volatility > 0:
            confidence_modifier = min(0.5, 0.5 / volatility)
            confidence = base_confidence - confidence_modifier
        else:
            # Perfect stability means high confidence
            confidence = 0.9
            
        # Ensure confidence is within bounds
        return max(0.1, min(0.9, confidence))
    
    def _determine_recommendation(self, surplus: float, predicted_surplus: float) -> Dict[str, Any]:
        """
        Determine trading recommendation based on current and predicted surplus
        
        Args:
            surplus: Current surplus value
            predicted_surplus: Predicted next surplus value
            
        Returns:
            Recommendation dictionary
        """
        # Simple rule-based recommendation system
        if surplus > SURPLUS_THRESHOLD and predicted_surplus > SURPLUS_THRESHOLD:
            # Sustained surplus - sell now
            action = "sell"
            amount = min(surplus, predicted_surplus)
        elif surplus > SURPLUS_THRESHOLD and predicted_surplus <= SURPLUS_THRESHOLD:
            # Current surplus but future deficit - sell some, store some
            action = "partial_sell"
            amount = surplus * 0.7  # Sell 70% of current surplus
        elif surplus <= DEFICIT_THRESHOLD and predicted_surplus <= DEFICIT_THRESHOLD:
            # Sustained deficit - buy energy
            action = "buy"
            amount = abs(min(surplus, predicted_surplus))
        elif surplus <= DEFICIT_THRESHOLD and predicted_surplus > DEFICIT_THRESHOLD:
            # Current deficit but improving - buy minimal
            action = "partial_buy"
            amount = abs(surplus) * 0.7  # Buy 70% of current deficit
        else:
            # Stable near-zero or mixed signals - wait
            action = "wait"
            amount = 0
            
        return {
            "action": action,
            "amount_kwh": round(amount, 2)
        }
    
    def get_recommendation(self, node: str) -> Dict[str, Any]:
        """
        Get trading recommendation for a specific node
        
        Args:
            node: Name of the node
            
        Returns:
            Recommendation dictionary with action and confidence
        """
        # Get current state
        current_snapshot = store.get_node_latest(node)
        
        if not current_snapshot:
            return {
                "node": node,
                "error": "No data available for this node",
                "suggestion": "wait",
                "confidence": 0.0,
                "recommended_kwh": 0.0
            }
        
        # Get current surplus
        current_surplus = current_snapshot["surplus_kwh"]
        
        # Predict next surplus
        predicted_surplus = self._predict_next_surplus(node)
        
        if predicted_surplus is None:
            return {
                "node": node,
                "error": "Could not make prediction",
                "suggestion": "wait",
                "confidence": 0.0,
                "recommended_kwh": 0.0
            }
        
        # Calculate confidence
        confidence = self._calculate_confidence(node, predicted_surplus)
        
        # Determine recommendation
        recommendation = self._determine_recommendation(current_surplus, predicted_surplus)
        
        # Prepare result
        result = {
            "node": node,
            "current_surplus_kwh": current_surplus,
            "predicted_next_surplus_kwh": predicted_surplus,
            "suggestion": recommendation["action"],
            "confidence": round(confidence, 2),
            "recommended_kwh": recommendation["amount_kwh"]
        }
        
        logger.info(f"Recommendation for {node}: {recommendation['action']} {recommendation['amount_kwh']} kWh, confidence: {confidence:.2f}")
        return result

# Create singleton instance
advisor = TradeAdvisor()
