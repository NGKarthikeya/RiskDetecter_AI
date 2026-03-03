#!/usr/bin/env python3
"""
Verify smart contract deployment and provide alternative explorer links
"""
from algosdk.v2client import algod

# Initialize client
client = algod.AlgodClient("", "https://testnet-api.algonode.cloud")

app_id = 756440724

print("="*70)
print("SMART CONTRACT VERIFICATION")
print("="*70)

try:
    # Get application info
    app_info = client.application_info(app_id)
    params = app_info["params"]
    
    print(f"\n✅ Smart Contract is LIVE and OPERATIONAL")
    print(f"\n📱 App ID: {app_id}")
    print(f"👤 Creator: {params['creator']}")
    print(f"🌐 Network: Algorand TestNet")
    
    # Get approval and clear programs
    print(f"\n📝 Contract Details:")
    print(f"   Global State Schema: {params.get('global-state-schema', {})}")
    print(f"   Local State Schema: {params.get('local-state-schema', {})}")
    
    print("\n🔗 Alternative Block Explorers:")
    print(f"   1. Pera Explorer: https://explorer.perawallet.app/application/{app_id}/?network=testnet")
    print(f"   2. AlgoExplorer (backup): https://testnet.algoexplorer.io/application/{app_id}")
    print(f"   3. Allo.info: https://allo.info/application/{app_id}/testnet")
    print(f"   4. AlgoScan: https://testnet.algoscan.app/app/{app_id}")
    
    print("\n✅ Your smart contract is successfully deployed!")
    print("   You can interact with it through your backend API")
    
except Exception as e:
    print(f"\n❌ Error verifying contract: {e}")
    print("\nAlternative verification methods:")
    print(f"   1. Pera Explorer: https://explorer.perawallet.app/application/{app_id}/?network=testnet")
    print(f"   2. AlgoScan: https://testnet.algoscan.app/app/{app_id}")

print("\n" + "="*70)
