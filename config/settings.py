# config/settings.py
import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class TradingConfig:
    """ES ML Trading Configuration"""
    
    # Trading Parameters
    SYMBOL: str = "ES"
    DAILY_PROFIT_TARGET: float = 5000.0
    MAX_DAILY_LOSS: float = 1500.0
    POSITION_SIZE: int = 2
    
    # ML Model Parameters
    MODEL_RETRAIN_INTERVAL: int = 24  # hours
    MIN_CONFIDENCE_THRESHOLD: float = 0.70
    FEATURE_LOOKBACK_PERIODS: int = 1000
    
    # Risk Management
    MAX_POSITION_SIZE: int = 3
    STOP_LOSS_POINTS: float = 15.0    # ES points
    TAKE_PROFIT_POINTS: float = 25.0  # ES points
    MAX_HOLD_TIME_HOURS: float = 6.0
    
    # API Configuration (replace with your actual values)
    API_KEY: str = os.getenv("TRADING_API_KEY", "your_api_key_here")
    SECRET_KEY: str = os.getenv("TRADING_SECRET_KEY", "your_secret_key_here")
    ENVIRONMENT: str = os.getenv("TRADING_ENV", "demo")  # "demo" or "live"
    
    # Data Configuration
    DATA_SOURCE: str = "local"  # "local" for simulation
    TIMEFRAME: str = "1m"
    MAX_HISTORICAL_BARS: int = 100000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/es_ml_trading.log"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Create global config instance
config = TradingConfig()