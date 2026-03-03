#!/usr/bin/env python3
"""
Retrieve Application ID from deployed smart contract transaction
"""
from algosdk.v2client import algod
import time

# Initialize client
client = algod.AlgodClient("", "https://testnet-api.algonode.cloud")

# Transaction ID from deployment
txid = "RPY2TVGZRGAFI36V6NWIAPK74CYTOWPZTX677NKXSIQVY72N24OA"

print("⏳ Checking transaction status...")
time.sleep(2)

try:
    # Try to get transaction info
    info = client.pending_transaction_info(txid)
    
    # Check various possible fields for app ID
    app_id = (
        info.get('application-index') or 
        info.get('created-application-index') or
        info.get('txn', {}).get('txn', {}).get('apid')
    )
    
    if app_id:
        print(f"\n✅ Found Application ID: {app_id}")
        print(f"🔗 Application: https://testnet.algoexplorer.io/application/{app_id}")
        
        # Save to .env
        with open("backend/.env", "a") as f:
            f.write(f"\nSUPPLY_CHAIN_APP_ID={app_id}\n")
        print(f"\n✅ Saved SUPPLY_CHAIN_APP_ID={app_id} to backend/.env")
    else:
        # Try using confirmed round
        if 'confirmed-round' in info:
            print(f"✅ Transaction confirmed in round {info['confirmed-round']}")
            print("\n⚠️  App ID not immediately available in transaction info")
            print("Checking indexer API...")
            
            # Use indexer to get the app ID
            try:
                from algosdk.v2client import indexer
                indexer_client = indexer.IndexerClient("", "https://testnet-idx.algonode.cloud")
                txn_result = indexer_client.transaction(txid)
                
                if 'created-application-index' in txn_result.get('transaction', {}):
                    app_id = txn_result['transaction']['created-application-index']
                    print(f"\n✅ Found Application ID from indexer: {app_id}")
                    print(f"🔗 Application: https://testnet.algoexplorer.io/application/{app_id}")
                    
                    with open("backend/.env", "a") as f:
                        f.write(f"\nSUPPLY_CHAIN_APP_ID={app_id}\n")
                    print(f"\n✅ Saved SUPPLY_CHAIN_APP_ID={app_id} to backend/.env")
                else:
                    print("⚠️  App ID not found in indexer either")
                    print(f"Check manually: https://testnet.algoexplorer.io/tx/{txid}")
            except Exception as idx_error:
                print(f"⚠️  Indexer lookup failed: {idx_error}")
                print(f"Check manually: https://testnet.algoexplorer.io/tx/{txid}")
        else:
            pool_error = info.get('pool-error', 'Pending confirmation')
            print(f"⚠️  Transaction status: {pool_error}")
            print(f"🔗 Check status: https://testnet.algoexplorer.io/tx/{txid}")
            
except Exception as e:
    print(f"❌ Error: {e}")
    print(f"\nPlease check the transaction manually:")
    print(f"🔗 https://testnet.algoexplorer.io/tx/{txid}")
    print("\nOnce you find the Application ID, add it to backend/.env as:")
    print("SUPPLY_CHAIN_APP_ID=<your_app_id>")
