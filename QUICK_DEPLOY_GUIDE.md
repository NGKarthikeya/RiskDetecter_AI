# ⚡ **Quick Reference: Deploy & Test Smart Contracts**

## 🎯 **TL;DR - 3 Commands to Deploy**

```powershell
# 1. Deploy smart contract
python scripts/quick_deploy_smart_contract.py

# 2. Note the APP_ID from output
# 3. Add to backend/.env: SUPPLY_CHAIN_APP_ID={APP_ID}

# 4. Restart backend
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

---

## ✅ **Pre-Deployment Checklist**

- [ ] `.env` file exists with `LUTE_MNEMONIC` and `ALGOD_SERVER`
- [ ] Lute wallet has ≥ 0.1 ALGO in TestNet (check: `python scripts/check_balance.py`)
- [ ] Backend is **NOT** running
- [ ] Python 3.9+ installed

**If missing 0.1 ALGO:**
```powershell
python scripts/fresh_remote_setup.py  # Funds wallet from faucet
```

---

## 🚀 **Deployment Steps**

### **Step 1: Deploy Smart Contract**
```powershell
cd c:\Users\Ayush\OneDrive\Desktop\SIT_HACKATHON
python scripts/quick_deploy_smart_contract.py
```

**Expected Output:**
```
✓ Environment check passed
✓ Balance check: 3.997 ALGO
✓ Smart contract deployed!
  App ID: 1234567890
  Deployer: MLQIZH...
  TX ID: ABC123DEF456...
  Explorer: https://lora.algokit.io/testnet/application/1234567890

Next Steps:
1. Add to backend/.env: SUPPLY_CHAIN_APP_ID=1234567890
2. Restart backend
3. Test via Swagger: http://localhost:8000/docs
```

**Save the App ID!** (You'll need it in Step 2)

---

### **Step 2: Update Backend Configuration**

**Add to `backend\.env`:**
```
SUPPLY_CHAIN_APP_ID=1234567890
```

Full `.env` should now have:
```
PYTHONPATH=.
LUTE_MNEMONIC="your mnemonic here"
ALGOD_SERVER=https://testnet-api.algonode.cloud
ALGOD_TOKEN=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
SUPPLY_CHAIN_APP_ID=1234567890
```

---

### **Step 3: Restart Backend**

**Terminal 1 (if backend is running):**
```powershell
# Kill it (Ctrl+C)
```

**Terminal 2 (new or fresh):**
```powershell
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

**Success Indicator:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     SmartContractIntegration initialized with App ID: 1234567890
```

---

## 🧪 **Test Smart Contract Integration**

### **Via Swagger UI**

1. Open: http://localhost:8000/docs
2. Find: **POST /score** endpoint
3. Click "Try it out"
4. Use this payload (fraudulent shipment):
```json
{
  "shipment_id": "TEST-FRAUD-123",
  "origin": "shanghai",
  "destination": "new_york",
  "product_type": "electronics",
  "quantity": 100,
  "declared_value": 50000,
  "weight_kg": 500,
  "temperature_c": -5,
  "humidity_percent": 85,
  "origin_country": "china",
  "destination_country": "us",
  "carrier": "dhl",
  "shipping_method": "air",
  "declared_delivery_days": 14,
  "supplier_rating": 2.0,
  "previous_anomalies": 3,
  "document_inconsistencies": 2,
  "inspection_flags": 2,
  "route_anomalies": 1,
  "price_variance": 0.3
}
```

5. Click "Execute"

6. **Expected Response:**
```json
{
  "shipment_id": "TEST-FRAUD-123",
  "is_anomaly": true,
  "risk_score": 0.9876,
  "fraud_type": "PRICE_VARIANCE_FRAUD",
  "severity": 5,
  "recommendation": "REJECT",
  "algorand_tx_id": "ABC123DEF456...",
  "smart_contract_tx": "XYZ789ABC123...",
  "timestamp": "2024-01-15T14:23:45Z"
}
```

✅ Both TX IDs present? Smart contract is working!

---

## 🔍 **Verify on Blockchain Explorer**

### **Check Audit Trail (Algorand TX)**

1. Copy `algorand_tx_id` from response
2. Go to: https://lora.algokit.io/testnet/tx/ABC123DEF456
3. Should see:
   - Status: ✅ CONFIRMED
   - Note field: `{"fraud_type":"PRICE_VARIANCE_FRAUD","risk_score":0.9876,"severity":5}`

### **Check Smart Contract State (App TX)**

1. Copy `smart_contract_tx` from response
2. Go to: https://lora.algokit.io/testnet/tx/XYZ789ABC123
3. Should see:
   - Transaction type: `appl` (application call)
   - Group size: 1
   - Status: ✅ CONFIRMED

### **Check Smart Contract State**

1. Go to: https://lora.algokit.io/testnet/application/{APP_ID}
2. Look for "State" tab
3. Should see:
   - Supplier account created
   - Reputation: 95 (decreased from 100)
   - Flagged count: 1

---

## 📊 **What Each Transaction Does**

### **Algorand TX (Audit Trail)**
```
Immutable Record of Fraud
├─ What: Fraud detected
├─ When: Timestamp
├─ Who: Your system
├─ How: ML model + features
└─ Where: Blockchain ledger (forever)

Cost: 0.001 ALGO
Owner: Your Lute wallet
```

### **Smart Contract TX (Automation)**
```
Smart Contract Execution
├─ Method: report_fraud()
├─ Action: Update supplier state
│   ├─ Reputation: 100 → 95
│   ├─ Flagged count: 0 → 1
│   ├─ Fraud type logged
│   └─ Timestamp recorded
├─ Event: FRAUD_REPORTED emitted
└─ Result: Reputation DECREASED on-chain

Cost: 0.001 ALGO
Owner: Your smart contract app
```

---

## 🎬 **Demo Presentation Flow**

**For Judges/Stakeholders:**

1. **Setup (30 sec)**
   ```
   Show:
   - Swagger UI open
   - Backend running (port 8000)
   - Smart contract deployed (App ID visible)
   ```

2. **Submit Fraudulent Shipment (30 sec)**
   - Fill fraudulent payload in Swagger
   - Click Execute
   - Show both TX IDs in response

3. **Verify Audit Trail (45 sec)**
   - Copy `algorand_tx_id`
   - Open in explorer
   - Show immutable fraud record on blockchain
   - Highlight fraud type & score in note field

4. **Verify Smart Contract Execution (45 sec)**
   - Copy `smart_contract_tx`
   - Open in explorer
   - Show method call: `report_fraud`
   - Highlight state changes: Reputation 100→95

5. **Explain Impact (1 min)**
   ```
   This system:
   ✓ Detects fraud in real-time (ML)
   ✓ Logs immutably (Blockchain)
   ✓ Enforces automatically (Smart Contract)
   ✓ No single point of failure (Decentralized)
   ✓ Cost: $0.0004 per fraud (Economics)
   ✓ Scales infinitely (Algorand: 10k TPS)
   ```

**Total Demo Time: 3-4 minutes** ⏱️

---

## 🆘 **Troubleshooting**

### **Problem: "App ID not found in response"**
```
Solution:
1. Check smart_contract.py imported correctly in main.py
2. Restart backend
3. Rerun deployment
```

### **Problem: "Smart Contract TX is null"**
```
Possible Causes:
1. SUPPLY_CHAIN_APP_ID not set in .env
2. App ID wrong in .env
3. Backend not restarted after adding App ID

Solution:
1. Verify backend/.env has SUPPLY_CHAIN_APP_ID={APP_ID}
2. Restart backend
3. Retest
```

### **Problem: "407 error when calling smart contract"**
```
Cause: Lute wallet doesn't have enough ALGO
Solution:
1. Check balance: python scripts/check_balance.py
2. If < 0.1: python scripts/fresh_remote_setup.py
3. Wait 1 min for TestNet to confirm
4. Retest
```

### **Problem: "Smart contract deployment failed"**
```
Cause: Usually network issue or insufficient ALGO

Solution:
1. Check network: 
   python -c "from algosdk.v2client import algod; client = algod.AlgodClient('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', 'https://testnet-api.algonode.cloud'); status = client.status(); print('Status:', status['last-round'])"
2. Check balance: python scripts/check_balance.py
3. Retry deployment
```

---

## 📈 **Advanced: Check Supplier Reputation in Code**

```python
from backend.api.smart_contract import get_smart_contract_integration

sc = get_smart_contract_integration()
result = sc.get_supplier_reputation("SUPPLIER_ADDRESS_HERE")
print(f"Reputation: {result['reputation']}/100")
```

---

## 🎯 **Success Criteria**

✅ Backend shows: `SmartContractIntegration initialized with App ID: {ID}`  
✅ Swagger returns both TX IDs  
✅ Audit TX visible on explorer  
✅ Smart Contract TX shows state change  
✅ Supplier reputation decreased on-chain  

**All 5 ✅? You're done!**

---

## 📞 **Next Actions**

1. **Immediate**: Run `python scripts/quick_deploy_smart_contract.py`
2. **Update**: Add APP_ID to `backend/.env`
3. **Restart**: Run backend
4. **Test**: Use Swagger payload above
5. **Verify**: Check both TX IDs on explorer

**Estimated time: 5 minutes** ⏱️

