#!/usr/bin/env python3
"""
COMPREHENSIVE DEPLOYMENT READINESS CHECK
Scans the entire codebase and verifies all deployment requirements
"""
import os
import sys
from pathlib import Path
from typing import List, Tuple

print("="*80)
print("DEPLOYMENT READINESS AUDIT")
print("="*80)

issues: List[Tuple[str, str, str]] = []  # (severity, category, message)
warnings: List[Tuple[str, str]] = []  # (category, message)
passed: List[Tuple[str, str]] = []  # (category, message)

def check_file_exists(path: str, description: str, critical: bool = True):
    """Check if a critical file exists"""
    if Path(path).exists():
        passed.append(("File Check", f"✅ {description}: {path}"))
        return True
    else:
        if critical:
            issues.append(("CRITICAL", "Missing File", f"❌ {description}: {path}"))
        else:
            warnings.append(("Missing File", f"⚠️  {description}: {path}"))
        return False

def check_env_var(var_name: str, description: str, critical: bool = True):
    """Check if environment variable is set"""
    from dotenv import load_dotenv
    load_dotenv("backend/.env")
    
    value = os.getenv(var_name)
    if value and value.strip():
        passed.append(("Environment", f"✅ {description}: {var_name}"))
        return True
    else:
        if critical:
            issues.append(("CRITICAL", "Environment", f"❌ {description}: {var_name}"))
        else:
            warnings.append(("Environment", f"⚠️  {description}: {var_name}"))
        return False

print("\n" + "="*80)
print("1. CRITICAL FILES CHECK")
print("="*80)

# Backend files
check_file_exists("backend/api/main.py", "Backend API Main")
check_file_exists("backend/api/models.py", "API Models")
check_file_exists("backend/api/database.py", "Database Handler")
check_file_exists("backend/api/algorand.py", "Algorand Integration")
check_file_exists("backend/api/smart_contract.py", "Smart Contract Integration")
check_file_exists("backend/ml/inference.py", "ML Inference")
check_file_exists("backend/ml/models/isolation_forest_v1.pkl", "Trained ML Model")
check_file_exists("backend/.env", "Environment Configuration")
check_file_exists("requirements.txt", "Python Requirements")

# Smart Contract files
check_file_exists("SIT_HACKATHON/projects/SIT_HACKATHON-contracts/smart_contracts/hello_world/contract.py", "Smart Contract")

# Frontend files
check_file_exists("SIT_HACKATHON/projects/SIT_HACKATHON-frontend/src/main.tsx", "Frontend Entry")
check_file_exists("SIT_HACKATHON/projects/SIT_HACKATHON-frontend/src/App.tsx", "Frontend App")
check_file_exists("SIT_HACKATHON/projects/SIT_HACKATHON-frontend/package.json", "Frontend Dependencies")

print("\n" + "="*80)
print("2. ENVIRONMENT VARIABLES CHECK")
print("="*80)

check_env_var("LUTE_MNEMONIC", "Wallet Mnemonic", critical=True)
check_env_var("ALGOD_SERVER", "Algorand Node", critical=True)
check_env_var("SUPPLY_CHAIN_APP_ID", "Smart Contract App ID", critical=False)

print("\n" + "="*80)
print("3. PYTHON DEPENDENCIES CHECK")
print("="*80)

required_packages = [
    ("fastapi", "FastAPI Framework"),
    ("uvicorn", "ASGI Server"),
    ("algosdk", "Algorand SDK"),
    ("pyteal", "PyTeal"),
    ("sklearn", "ML Framework"),
    ("pandas", "Data Processing"),
    ("numpy", "Numerical Computing"),
    ("pydantic", "Data Validation"),
]

for package, desc in required_packages:
    try:
        __import__(package.replace("-", "_"))
        passed.append(("Dependencies", f"✅ {desc}: {package}"))
    except ImportError:
        issues.append(("CRITICAL", "Dependencies", f"❌ {desc}: {package}"))

print("\n" + "="*80)
print("4. BACKEND API CHECK")
print("="*80)

try:
    sys.path.insert(0, "backend")
    from api.main import app
    passed.append(("Backend", "✅ FastAPI app imports successfully"))
except Exception as e:
    issues.append(("CRITICAL", "Backend", f"❌ FastAPI import failed: {e}"))

print("\n" + "="*80)
print("5. ML MODEL CHECK")
print("="*80)

try:
    import joblib
    model = joblib.load("backend/ml/models/isolation_forest_v1.pkl")
    passed.append(("ML Model", f"✅ Model loaded: {type(model).__name__}"))
except Exception as e:
    issues.append(("CRITICAL", "ML Model", f"❌ Model load failed: {e}"))

print("\n" + "="*80)
print("6. ALGORAND CONNECTIVITY CHECK")
print("="*80)

try:
    from algosdk.v2client import algod
    client = algod.AlgodClient("", "https://testnet-api.algonode.cloud")
    status = client.status()
    passed.append(("Algorand", f"✅ TestNet connected: Round {status['last-round']}"))
except Exception as e:
    issues.append(("CRITICAL", "Algorand", f"❌ TestNet connection failed: {e}"))

print("\n" + "="*80)
print("7. SMART CONTRACT DEPLOYMENT CHECK")
print("="*80)

try:
    from dotenv import load_dotenv
    load_dotenv("backend/.env")
    app_id = os.getenv("SUPPLY_CHAIN_APP_ID")
    
    if app_id:
        from algosdk.v2client import algod
        client = algod.AlgodClient("", "https://testnet-api.algonode.cloud")
        app_info = client.application_info(int(app_id))
        passed.append(("Smart Contract", f"✅ Contract deployed: App ID {app_id}"))
        passed.append(("Smart Contract", f"✅ Creator: {app_info['params']['creator']}"))
    else:
        warnings.append(("Smart Contract", "⚠️  SUPPLY_CHAIN_APP_ID not set"))
except Exception as e:
    warnings.append(("Smart Contract", f"⚠️  Contract verification failed: {e}"))

print("\n" + "="*80)
print("8. DATABASE CHECK")
print("="*80)

db_path = Path("backend/shipments.db")
if db_path.exists():
    size_kb = db_path.stat().st_size / 1024
    passed.append(("Database", f"✅ SQLite database exists ({size_kb:.1f} KB)"))
else:
    warnings.append(("Database", "⚠️  Database will be created on first run"))

print("\n" + "="*80)
print("9. PORT AVAILABILITY CHECK")
print("="*80)

import socket

def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

backend_port = 8000
frontend_port = 5176

if is_port_in_use(backend_port):
    passed.append(("Ports", f"✅ Backend running on port {backend_port}"))
else:
    warnings.append(("Ports", f"⚠️  Backend not running on port {backend_port}"))

if is_port_in_use(frontend_port):
    passed.append(("Ports", f"✅ Frontend running on port {frontend_port}"))
else:
    warnings.append(("Ports", f"⚠️  Frontend not running on port {frontend_port}"))

print("\n" + "="*80)
print("10. SECURITY CHECK")
print("="*80)

# Check .gitignore
if check_file_exists(".gitignore", "Git Ignore File", critical=False):
    with open(".gitignore", "r") as f:
        gitignore_content = f.read()
        if ".env" in gitignore_content or "*.env" in gitignore_content:
            passed.append(("Security", "✅ .env files in .gitignore"))
        else:
            issues.append(("HIGH", "Security", "❌ .env files NOT in .gitignore!"))

# Check if .env is tracked by git
import subprocess
try:
    result = subprocess.run(
        ["git", "ls-files", "backend/.env"],
        capture_output=True,
        text=True,
        timeout=5
    )
    if result.stdout.strip():
        issues.append(("HIGH", "Security", "❌ backend/.env is tracked by Git!"))
    else:
        passed.append(("Security", "✅ backend/.env not tracked by Git"))
except:
    warnings.append(("Security", "⚠️  Could not check Git status"))

print("\n" + "="*80)
print("DEPLOYMENT READINESS SUMMARY")
print("="*80)

print(f"\n✅ PASSED CHECKS: {len(passed)}")
for category, message in passed:
    print(f"   {message}")

if warnings:
    print(f"\n⚠️  WARNINGS: {len(warnings)}")
    for category, message in warnings:
        print(f"   {message}")

if issues:
    print(f"\n❌ CRITICAL ISSUES: {len(issues)}")
    for severity, category, message in issues:
        print(f"   [{severity}] {message}")

print("\n" + "="*80)

# Final verdict
if len(issues) == 0:
    if len(warnings) == 0:
        print("🎉 VERDICT: FULLY READY FOR PRODUCTION DEPLOYMENT")
        print("="*80)
        print("\nAll checks passed! Your system is production-ready.")
        print("\n📋 Deployment Checklist:")
        print("   ✅ All critical files present")
        print("   ✅ Environment variables configured")
        print("   ✅ Dependencies installed")
        print("   ✅ ML model trained and loaded")
        print("   ✅ Algorand TestNet connected")
        print("   ✅ Smart contract deployed")
        print("   ✅ Backend and Frontend operational")
        print("   ✅ Security measures in place")
        sys.exit(0)
    else:
        print("✅ VERDICT: READY FOR DEPLOYMENT (WITH MINOR WARNINGS)")
        print("="*80)
        print(f"\nYour system is ready for deployment with {len(warnings)} minor warnings.")
        print("These warnings are not critical and won't prevent deployment.")
        sys.exit(0)
else:
    print("❌ VERDICT: NOT READY FOR DEPLOYMENT")
    print("="*80)
    print(f"\nFound {len(issues)} critical issues that must be resolved before deployment.")
    print("\n🔧 Required Actions:")
    for severity, category, message in issues:
        print(f"   • {message}")
    sys.exit(1)
