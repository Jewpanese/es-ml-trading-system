# test_setup.py - Verify your ES ML bot setup
import sys
import os

def test_python_version():
    """Test Python version"""
    print("Testing Python version...")
    if sys.version_info >= (3, 8):
        print(f"✅ Python {sys.version.split()[0]} - OK")
        return True
    else:
        print(f"❌ Python {sys.version.split()[0]} - Need 3.8+")
        return False

def test_required_packages():
    """Test required packages"""
    print("\nTesting required packages...")
    required_packages = {
        'pandas': 'pandas',
        'numpy': 'numpy', 
        'sklearn': 'scikit-learn',
        'joblib': 'joblib'
    }
    
    all_good = True
    for package, install_name in required_packages.items():
        try:
            __import__(package)
            print(f"✅ {install_name} - OK")
        except ImportError:
            print(f"❌ {install_name} - MISSING")
            print(f"   Install with: pip install {install_name}")
            all_good = False
    
    return all_good

def test_directory_structure():
    """Test directory structure"""
    print("\nTesting directory structure...")
    required_dirs = ['config', 'src', 'data', 'utils']
    required_files = [
        'config/settings.py',
        'src/es_ml_bot.py', 
        'data/local_data_client.py',
        'utils/logging_config.py'
    ]
    
    all_good = True
    
    # Check directories
    for directory in required_dirs:
        if os.path.exists(directory):
            print(f"✅ Directory {directory}/ - OK")
        else:
            print(f"❌ Directory {directory}/ - MISSING")
            all_good = False
    
    # Check files
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ File {file_path} - OK")
        else:
            print(f"❌ File {file_path} - MISSING")
            all_good = False
    
    return all_good

def test_imports():
    """Test importing our modules"""
    print("\nTesting module imports...")
    
    try:
        from config.settings import config
        print("✅ config.settings - OK")
    except ImportError as e:
        print(f"❌ config.settings - FAILED: {e}")
        return False
    
    try:
        from utils.logging_config import setup_logging
        print("✅ utils.logging_config - OK")
    except ImportError as e:
        print(f"❌ utils.logging_config - FAILED: {e}")
        return False
    
    try:
        from data.local_data_client import LocalDataClient, LocalBrokerClient
        print("✅ data.local_data_client - OK")
    except ImportError as e:
        print(f"❌ data.local_data_client - FAILED: {e}")
        return False
    
    try:
        # Don't import the full bot yet, just check if the file exists and has the right class
        with open('src/es_ml_bot.py', 'r') as f:
            content = f.read()
            if 'class ESMLTradingBot' in content:
                print("✅ src.es_ml_bot - OK")
            else:
                print("❌ src.es_ml_bot - ESMLTradingBot class not found")
                return False
    except FileNotFoundError:
        print("❌ src.es_ml_bot - File not found")
        return False
    except Exception as e:
        print(f"❌ src.es_ml_bot - Error: {e}")
        return False
    
    return True

def test_configuration():
    """Test configuration"""
    print("\nTesting configuration...")
    
    try:
        from config.settings import config
        
        # Check key configuration values
        checks = [
            ('SYMBOL', 'ES'),
            ('DAILY_PROFIT_TARGET', 5000.0),
            ('ENVIRONMENT', 'demo')
        ]
        
        for attr, expected in checks:
            if hasattr(config, attr):
                value = getattr(config, attr)
                if value == expected:
                    print(f"✅ {attr} = {value} - OK")
                else:
                    print(f"⚠️  {attr} = {value} (expected {expected})")
            else:
                print(f"❌ {attr} - MISSING")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("ES ML TRADING BOT - SETUP VERIFICATION")
    print("=" * 60)
    
    tests = [
        test_python_version,
        test_required_packages,
        test_directory_structure,
        test_imports,
        test_configuration
    ]
    
    results = []
    for test in tests:
        result = test()
        results.append(result)
        print()
    
    # Summary
    print("=" * 60)
    print("SETUP VERIFICATION SUMMARY")
    print("=" * 60)
    
    if all(results):
        print("🎉 ALL TESTS PASSED!")
        print("Your ES ML bot is ready to run!")
        print("\nTo start trading, run:")
        print("python main.py")
    else:
        print("❌ SOME TESTS FAILED!")
        print("Please fix the issues above before running the bot.")
        
        if not results[1]:  # Package test failed
            print("\nTo install missing packages:")
            print("pip install pandas numpy scikit-learn joblib")
    
    print("=" * 60)

if __name__ == "__main__":
    main()