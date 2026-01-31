# main_ml_fixed.py - Integration with successful ES ML Bot
import asyncio
import logging
import sys
import os
from datetime import datetime
import signal

# Add the src directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config.settings import config
from utils.logging_config import setup_logging
from src.es_ml_bot import ESMLTradingBot

class MLTradingSystem:
    """Main ML Trading System that runs the successful ES ML Bot"""
    
    def __init__(self):
        self.config = config
        self.is_running = False
        self.bots = {}
        
        # Setup logging
        setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # System configuration
        self.daily_target = getattr(config, 'DAILY_PROFIT_TARGET', 5000)
        self.max_daily_loss = getattr(config, 'MAX_DAILY_LOSS', 1500)
        
    async def initialize_system(self):
        """Initialize the ML trading system"""
        self.logger.info("="*80)
        self.logger.info("INITIALIZING ML TRADING SYSTEM")
        self.logger.info("="*80)
        self.logger.info(f"Daily Profit Target: ${self.daily_target:,}")
        self.logger.info(f"Maximum Daily Loss: ${self.max_daily_loss:,}")
        self.logger.info(f"Environment: {getattr(config, 'ENVIRONMENT', 'demo').upper()}")
        self.logger.info("Primary Symbol: ES (E-mini S&P 500)")
        
        # Verify configuration
        if not self._verify_configuration():
            self.logger.error("Configuration verification failed!")
            return False
        
        # Initialize ES ML Bot
        try:
            self.logger.info("[SYSTEM] Initializing ES ML Trading Bot...")
            es_bot = ESMLTradingBot()
            await es_bot.initialize()
            
            self.bots['ES'] = es_bot
            
            self.logger.info("[SYSTEM] ES ML Bot initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"[SYSTEM] Failed to initialize ES bot: {e}")
            return False
    
    def _verify_configuration(self):
        """Verify system configuration"""
        try:
            required_attrs = ['SYMBOL', 'API_KEY', 'SECRET_KEY']
            
            for attr in required_attrs:
                if not hasattr(config, attr):
                    self.logger.error(f"Missing required configuration: {attr}")
                    return False
            
            # Set ES as primary symbol if not specified
            if not hasattr(config, 'SYMBOL') or config.SYMBOL != 'ES':
                config.SYMBOL = 'ES'
                self.logger.info("[CONFIG] Set primary symbol to ES")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Configuration verification error: {e}")
            return False
    
    async def start_trading(self):
        """Start the ML trading system"""
        self.logger.info("="*80)
        self.logger.info("STARTING ML TRADING SYSTEM")
        self.logger.info("="*80)
        
        self.is_running = True
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        try:
            # Start ES ML Bot
            if 'ES' in self.bots:
                self.logger.info("[SYSTEM] Starting ES ML Trading Bot...")
                
                # Run the ES bot
                await self.bots['ES'].start()
                
            else:
                self.logger.error("[SYSTEM] No ES bot available to start!")
                
        except KeyboardInterrupt:
            self.logger.info("[SYSTEM] Trading interrupted by user")
        except Exception as e:
            self.logger.error(f"[SYSTEM] Error in trading system: {e}")
        finally:
            await self._cleanup_system()
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"[SYSTEM] Received signal {signum}, initiating shutdown...")
        self.is_running = False
        
        # Signal all bots to stop
        for bot_name, bot in self.bots.items():
            if hasattr(bot, 'is_running'):
                bot.is_running = False
                self.logger.info(f"[SYSTEM] Signaled {bot_name} bot to stop")
    
    async def _cleanup_system(self):
        """Cleanup the trading system"""
        self.logger.info("[SYSTEM] Cleaning up ML trading system...")
        
        # Cleanup each bot
        for bot_name, bot in self.bots.items():
            try:
                if hasattr(bot, 'cleanup'):
                    await bot.cleanup()
                    self.logger.info(f"[SYSTEM] Cleaned up {bot_name} bot")
            except Exception as e:
                self.logger.error(f"[SYSTEM] Error cleaning up {bot_name} bot: {e}")
        
        # Final system statistics
        await self._log_final_statistics()
        
        self.logger.info("[SYSTEM] ML trading system shutdown complete")
    
    async def _log_final_statistics(self):
        """Log final system statistics"""
        self.logger.info("="*80)
        self.logger.info("FINAL ML TRADING SYSTEM STATISTICS")
        self.logger.info("="*80)
        
        total_pnl = 0.0
        total_trades = 0
        total_winning_trades = 0
        
        for bot_name, bot in self.bots.items():
            try:
                if hasattr(bot, 'daily_pnl') and hasattr(bot, 'trade_count'):
                    bot_pnl = getattr(bot, 'daily_pnl', 0.0)
                    bot_trades = getattr(bot, 'trade_count', 0)
                    bot_wins = getattr(bot, 'winning_trades', 0)
                    
                    total_pnl += bot_pnl
                    total_trades += bot_trades
                    total_winning_trades += bot_wins
                    
                    win_rate = (bot_wins / bot_trades * 100) if bot_trades > 0 else 0
                    avg_trade = (bot_pnl / bot_trades) if bot_trades > 0 else 0
                    
                    self.logger.info(f"{bot_name} RESULTS:")
                    self.logger.info(f"  Daily P&L: ${bot_pnl:.2f}")
                    self.logger.info(f"  Total Trades: {bot_trades}")
                    self.logger.info(f"  Winning Trades: {bot_wins}")
                    self.logger.info(f"  Win Rate: {win_rate:.1f}%")
                    self.logger.info(f"  Average Trade: ${avg_trade:.2f}")
                    
            except Exception as e:
                self.logger.error(f"Error getting statistics for {bot_name}: {e}")
        
        # Overall system statistics
        overall_win_rate = (total_winning_trades / total_trades * 100) if total_trades > 0 else 0
        overall_avg_trade = (total_pnl / total_trades) if total_trades > 0 else 0
        
        self.logger.info("-" * 40)
        self.logger.info("OVERALL SYSTEM RESULTS:")
        self.logger.info(f"  Total Daily P&L: ${total_pnl:.2f}")
        self.logger.info(f"  Target Achievement: {(total_pnl/self.daily_target)*100:.1f}%")
        self.logger.info(f"  Total Trades: {total_trades}")
        self.logger.info(f"  Overall Win Rate: {overall_win_rate:.1f}%")
        self.logger.info(f"  Overall Average Trade: ${overall_avg_trade:.2f}")
        
        # Performance assessment
        if total_pnl >= self.daily_target:
            self.logger.info("STATUS: DAILY TARGET ACHIEVED! 🎉")
        elif total_pnl > 0:
            self.logger.info("STATUS: PROFITABLE SESSION ✅")
        elif total_pnl > -self.max_daily_loss:
            self.logger.info("STATUS: MINOR LOSS - WITHIN LIMITS ⚠️")
        else:
            self.logger.info("STATUS: MAXIMUM LOSS REACHED ❌")
        
        self.logger.info("="*80)

# Configuration verification and setup
def verify_system_requirements():
    """Verify system requirements before starting"""
    logger = logging.getLogger(__name__)
    
    try:
        # Check Python version
        import sys
        if sys.version_info < (3, 8):
            logger.error("Python 3.8 or higher required")
            return False
        
        # Check required packages
        required_packages = [
            'sklearn', 'pandas', 'numpy', 'joblib'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            logger.error(f"Missing required packages: {', '.join(missing_packages)}")
            logger.error("Install with: pip install scikit-learn pandas numpy joblib")
            return False
        
        # Check if models directory exists
        models_dir = "../models"
        if not os.path.exists(models_dir):
            os.makedirs(models_dir)
            logger.info(f"Created models directory: {models_dir}")
        
        return True
        
    except Exception as e:
        logger.error(f"System verification error: {e}")
        return False

# Enhanced main function
async def main():
    """Main entry point for ML trading system"""
    
    # Setup basic logging for startup
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    
    try:
        # System startup banner
        logger.info("="*80)
        logger.info("ML TRADING SYSTEM STARTUP")
        logger.info("="*80)
        logger.info(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("Primary Strategy: ES ML Trading Bot")
        logger.info("="*80)
        
        # Verify system requirements
        if not verify_system_requirements():
            logger.error("System requirements not met. Exiting.")
            return
        
        # Initialize and start the trading system
        trading_system = MLTradingSystem()
        
        # Initialize system
        if await trading_system.initialize_system():
            logger.info("System initialization successful. Starting trading...")
            
            # Start trading
            await trading_system.start_trading()
            
        else:
            logger.error("System initialization failed. Exiting.")
            
    except KeyboardInterrupt:
        logger.info("System interrupted by user")
    except Exception as e:
        logger.error(f"Critical system error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        logger.info("ML Trading System session ended")

if __name__ == "__main__":
    # Run the ML trading system
    asyncio.run(main())