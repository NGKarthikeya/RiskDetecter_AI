#!/usr/bin/env python3
"""
Deploy smart contract with environment variables loaded
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment from backend .env
backend_path = Path("backend") / ".env"
if backend_path.exists():
    load_dotenv(backend_path)
    print(f"✅ Loaded environment from {backend_path}")
else:
    print(f"⚠️  {backend_path} not found, checking root .env")
    load_dotenv()

# Verify LUTE_MNEMONIC is set
if not os.getenv("LUTE_MNEMONIC"):
    print("❌ LUTE_MNEMONIC environment variable not set")
    sys.exit(1)

print("✅ Environment variables loaded successfully")

# Now import and run the deployment script
sys.path.insert(0, str(Path("scripts")))
from deploy_smart_contract import deploy_contract

# Execute deployment
try:
    success = deploy_contract()
    if success:
        print("\n✅ Smart contract deployment completed successfully")
        sys.exit(0)
    else:
        print("\n❌ Smart contract deployment failed")
        sys.exit(1)
except Exception as e:
    print(f"\n❌ Deployment error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
