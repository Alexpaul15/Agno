"""
Test the full system with mock model (no download needed).
"""
import sys
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

print("=" * 60)
print("Full System Test with Mock Model")
print("=" * 60)

try:
    print("\n[1] Testing model factory...")
    from config.model_factory import get_model
    model = get_model()
    print(f"   [OK] Model type: {type(model).__name__}")
    print(f"   [OK] Has model attribute: {hasattr(model, 'model')}")
    
    print("\n[2] Testing agent creation (this may show Agno validation errors)...")
    from agents.data_analysis_agent import create_data_analysis_agent
    daa = create_data_analysis_agent()
    print("   [OK] Data Analysis Agent created")
    
    from agents.risk_evaluation_agent import create_risk_evaluation_agent
    rea = create_risk_evaluation_agent()
    print("   [OK] Risk Evaluation Agent created")
    
    from agents.market_strategy_agent import create_market_strategy_agent
    msa = create_market_strategy_agent()
    print("   [OK] Market Strategy Agent created")
    
    print("\n[3] Testing system initialization...")
    from main import FinancialMultiAgentSystem
    system = FinancialMultiAgentSystem()
    print("   [OK] System initialized")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Full system test passed!")
    print("=" * 60)
    print("\nThe system is ready to use with mock model (test mode).")
    print("To use a real model, set LOCAL_MODEL_NAME in .env file.")
    print("=" * 60)
    
except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

