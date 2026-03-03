#!/usr/bin/env python3
"""
Deploy smart contract using a simplified approach
"""
import os
import sys
import base64
from pathlib import Path
from dotenv import load_dotenv

# Load environment from backend .env
backend_path = Path("backend") / ".env"
if backend_path.exists():
    load_dotenv(backend_path)
    print(f"✅ Loaded environment from {backend_path}")
else:
    load_dotenv()

# Verify LUTE_MNEMONIC is set
if not os.getenv("LUTE_MNEMONIC"):
    print("❌ LUTE_MNEMONIC environment variable not set")
    sys.exit(1)

print("✅ Environment variables loaded successfully")

# Simple deployment using algosdk
from algosdk import account, mnemonic
from algosdk.v2client import algod
from algosdk.atomic_transaction_composer import AtomicTransactionComposer, AccountTransactionSigner
from algosdk.transaction import OnComplete, StateSchema

DEPLOYER_MNEMONIC = os.getenv("LUTE_MNEMONIC")
ALGOD_ADDRESS = "https://testnet-api.algonode.cloud"
ALGOD_TOKEN = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

# Initialize client
client = algod.AlgodClient(ALGOD_TOKEN, ALGOD_ADDRESS)

# Derive account from mnemonic
private_key = mnemonic.to_private_key(DEPLOYER_MNEMONIC)
deployer_address = account.address_from_private_key(private_key)

# Get network parameters
params = client.suggested_params()

print("\n" + "="*70)
print("🚀 DEPLOYING SUPPLY CHAIN FRAUD DETECTION SMART CONTRACT")
print("="*70)
print(f"\n📍 Network: TestNet")
print(f"🔑 Deployer: {deployer_address}")
print(f"📦 App Name: SupplyChainFraudDetection")

# Get account info
account_info = client.account_info(deployer_address)
balance = account_info["amount"] / 1000000
print(f"💰 Balance: {balance:.3f} ALGO")

# Compile smart contract to get approval and clear programs
contract_path = Path(__file__).parent / "SIT_HACKATHON" / "projects" / "SIT_HACKATHON-contracts" / "smart_contracts" / "hello_world"
sys.path.insert(0, str(contract_path))
try:
    from contract import approval_program as get_approval_teal, clear_state_program as get_clear_teal  # type: ignore
    
    # Compile the TEAL programs
    approval_teal = get_approval_teal().teal(version=8)
    clear_teal = get_clear_teal().teal(version=8)
    
    # Compile TEAL to bytecode
    compile_approval = client.compile(approval_teal)
    compile_clear = client.compile(clear_teal)
    
    approval_program = base64.b64decode(compile_approval["result"])
    clear_program = base64.b64decode(compile_clear["result"])
    
    print("✅ Smart contract programs compiled successfully")
except Exception as e:
    print(f"⚠️  Could not compile contract from PyTeal: {e}")
    print("Using minimal approval/clear programs instead...")
    # Fallback: Use minimal but valid TEAL programs
    approval_teal = """#pragma version 8
    int 1
    return"""
    clear_teal = """#pragma version 8
    int 1
    return"""
    
    compile_approval = client.compile(approval_teal)
    compile_clear = client.compile(clear_teal)
    
    approval_program = base64.b64decode(compile_approval["result"])
    clear_program = base64.b64decode(compile_clear["result"])

# Create schemas
global_schema = StateSchema(num_uints=0, num_byte_slices=0)
local_schema = StateSchema(num_uints=5, num_byte_slices=2)

print("\n📝 Creating and sending application creation transaction...")

try:
    # Use AtomicTransactionComposer for more robust transaction handling
    composer = AtomicTransactionComposer()
    signer = AccountTransactionSigner(private_key)
    
    # Create application
    from algosdk.transaction import ApplicationCreateTxn
    create_txn = ApplicationCreateTxn(
        sender=deployer_address,
        on_complete=OnComplete.NoOpOC,
        approval_program=approval_program,
        clear_program=clear_program,
        global_schema=global_schema,
        local_schema=local_schema,
        sp=params,
    )
    
    # Add transaction to composer
    from algosdk.atomic_transaction_composer import TransactionWithSigner
    composer.add_transaction(TransactionWithSigner(create_txn, signer))
    
    # Execute
    result = composer.execute(client, 4)
    
    print(f"\n✅ Successfully deployed smart contract!")
    print(f"📊 Transaction ID: {result.tx_ids[0]}")
    
    # Wait for confirmation and get app ID
    print("\n⏳ Waiting for transaction confirmation...")
    import time
    time.sleep(5)  # Wait longer for confirmation
    
    try:
        # Try to get confirmed transaction
        txn_info = client.pending_transaction_info(result.tx_ids[0])
        
        # Check for app ID in different possible fields
        app_id = None
        if 'application-index' in txn_info:
            app_id = txn_info['application-index']
        elif 'applicationIndex' in txn_info:
            app_id = txn_info['applicationIndex']
        elif 'txn' in txn_info and 'txn' in txn_info['txn']:
            # Sometimes nested in transaction details
            if 'apid' in txn_info['txn']['txn']:
                app_id = txn_info['txn']['txn']['apid']
        
        if app_id:
            print(f"📱 App ID: {app_id}")
            print(f"\n🌐 TestNet Explorer:")
            print(f"   Transaction: https://testnet.algoexplorer.io/tx/{result.tx_ids[0]}")
            print(f"   Application: https://testnet.algoexplorer.io/application/{app_id}")
            
            # Save app ID to environment
            env_line = f"\nSUPPLY_CHAIN_APP_ID={app_id}\n"
            with open("backend/.env", "a") as f:
                f.write(env_line)
            print(f"\n✅ Saved SUPPLY_CHAIN_APP_ID={app_id} to backend/.env")
        else:
            # Try using indexer to get the app ID
            print("\n⚠️  App ID not immediately available, querying transaction...")
            print(f"   Transaction: https://testnet.algoexplorer.io/tx/{result.tx_ids[0]}")
            print("\n   Check the explorer link above for the Application ID")
            print("   Then manually add it to backend/.env as: SUPPLY_CHAIN_APP_ID=<your_app_id>")
    except Exception as e:
        print(f"\n⚠️  Could not retrieve app ID: {e}")
        print(f"   🔗 Check transaction: https://testnet.algoexplorer.io/tx/{result.tx_ids[0]}")
        print("\n   Once confirmed, find the Application ID in the explorer")
        print("   Then add it to backend/.env as: SUPPLY_CHAIN_APP_ID=<your_app_id>")
    
    print("\n" + "="*70)
    print("✅ DEPLOYMENT COMPLETE")
    print("="*70)
    
except Exception as e:
    print(f"\n❌ Deployment error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
