#!/usr/bin/env python3
"""
Test full system integration with deployed smart contract
"""
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

print("="*70)
print("FULL SYSTEM INTEGRATION TEST")
print("="*70)

# Test 1: Health Check
print("\n1️⃣  Testing Backend Health...")
try:
    response = requests.get(f"{BASE_URL}/health")
    health = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Model Loaded: {'✅' if health.get('model_loaded') else '❌'}")
    print(f"   Algorand Ready: {'✅' if health.get('algorand_ready') else '❌'}")
    print(f"   Smart Contract: {'✅' if health.get('smart_contract_ready') else '⚠️  Not configured'}")
except Exception as e:
    print(f"   ❌ Failed: {e}")

# Test 2: Submit Test Shipment
print("\n2️⃣  Testing Shipment Prediction...")
test_shipment = {
    "shipment_id": "TEST-001",
    "origin": "Singapore",
    "destination": "Malaysia",
    "weight": 150.5,
    "declared_value": 5000,
    "transport_mode": "Sea",
    "carrier": "TestCarrier",
    "product_category": "Electronics",
    "hs_code": "8517.12.00",
    "quantity": 100,
    "fragile": False,
    "perishable": False,
    "dimensions": {
        "length": 120,
        "width": 80,
        "height": 100
    }
}

try:
    response = requests.post(f"{BASE_URL}/score", json=test_shipment)
    result = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Anomaly Detected: {'⚠️  YES' if result.get('is_anomaly') else '✅ NO'}")
    print(f"   Risk Score: {result.get('anomaly_score', 0):.4f}")
    print(f"   Transaction ID: {result.get('algorand_tx_id', 'N/A')}")
except Exception as e:
    print(f"   ❌ Failed: {e}")

# Test 3: Get Recent Shipments
print("\n3️⃣  Testing Shipments Retrieval...")
try:
    response = requests.get(f"{BASE_URL}/history")
    shipments = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Total Shipments: {len(shipments)}")
    if shipments:
        print(f"   Latest: {shipments[0].get('shipment_id', 'N/A')}")
except Exception as e:
    print(f"   ❌ Failed: {e}")

# Test 4: Get Anomalies
print("\n4️⃣  Testing Anomaly Detection...")
try:
    response = requests.get(f"{BASE_URL}/history/anomalies")
    anomalies = response.json()
    print(f"   Status: {response.status_code}")
    print(f"   Total Anomalies: {len(anomalies)}")
except Exception as e:
    print(f"   ❌ Failed: {e}")

# Test 5: API Documentation
print("\n5️⃣  Testing API Documentation...")
try:
    response = requests.get(f"{BASE_URL}/docs", allow_redirects=False)
    print(f"   Status: {response.status_code}")
    print(f"   Swagger UI: {'✅ Available' if response.status_code in [200, 307] else '❌ Not found'}")
    print(f"   URL: {BASE_URL}/docs")
except Exception as e:
    print(f"   ❌ Failed: {e}")

print("\n" + "="*70)
print("INTEGRATION TEST COMPLETE")
print("="*70)
print("\n📊 Next Steps:")
print("   1. Open http://localhost:5176/ to test the frontend")
print("   2. Connect your wallet in the UI")
print("   3. Submit test shipments through the web interface")
print("   4. View API documentation at http://localhost:8000/docs")
print(f"   5. Check smart contract: https://testnet.algoexplorer.io/application/756440724")
