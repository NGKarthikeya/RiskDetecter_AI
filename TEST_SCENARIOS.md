# 🧪 Test Scenarios for Production System

**Backend:** Running on http://localhost:8000  
**Swagger UI:** http://localhost:8000/docs  
**Status:** ✅ All tests passing

---

## 🎯 Quick Test Commands

### **1. Run Full Test Suite**
```powershell
python scripts/test_production_blockchain.py
```
**Tests:**
- Health check
- Anomaly detection + blockchain
- Normal shipment (no blockchain)
- History verification

---

### **2. Single Quick Test**
```powershell
python scripts/final_verification.py
```
**Submits one fraudulent shipment and verifies blockchain logging**

---

### **3. Check Wallet Balance**
```powershell
python scripts/check_lute_wallet.py
```
**Shows:** Remaining ALGO balance and transaction count

---

## 📋 Manual Testing via Swagger UI

Open: http://localhost:8000/docs

### **Test Scenario 1: High-Risk Invoice Fraud** 🚨

**Endpoint:** `POST /score`

**Request Body:**
```json
{
  "shipment_id": "TEST-INVOICE-001",
  "supplier_id": "FraudCorp",
  "expected_delivery": "2026-01-01",
  "actual_delivery": "2026-01-05",
  "invoice_amount": 100000,
  "expected_amount": 20000,
  "quantity_ordered": 500,
  "quantity_received": 500,
  "route_changed": 0,
  "temperature_breach": 0,
  "supplier_rating": 3.0,
  "response_time_hrs": 48,
  "product_category": "Electronics",
  "supplier_country": "China"
}
```

**Expected Result:**
- ✅ `is_anomaly: true`
- ✅ `risk_type: "INVOICE_FRAUD"`
- ✅ `logged_to_chain: true`
- ✅ `algorand_tx_id: "..."`

**Why it's fraud:** Invoice is 400% over expected ($100k vs $20k)

---

### **Test Scenario 2: Severe Delivery Delay** ⏰

**Request Body:**
```json
{
  "shipment_id": "TEST-DELAY-001",
  "supplier_id": "SlowSupplier",
  "expected_delivery": "2026-01-01",
  "actual_delivery": "2026-03-01",
  "invoice_amount": 5000,
  "expected_amount": 5000,
  "quantity_ordered": 100,
  "quantity_received": 100,
  "route_changed": 0,
  "temperature_breach": 0,
  "supplier_rating": 2.5,
  "response_time_hrs": 120,
  "product_category": "Medical Supplies",
  "supplier_country": "India"
}
```

**Expected Result:**
- ✅ `is_anomaly: true`
- ✅ `risk_type: "DELIVERY_DELAY"`
- ✅ `severity: 4 or 5`
- ✅ `logged_to_chain: true`

**Why it's fraud:** 60 days late delivery (critical for medical supplies)

---

### **Test Scenario 3: Quantity Shortage** 📦

**Request Body:**
```json
{
  "shipment_id": "TEST-QUANTITY-001",
  "supplier_id": "ThiefSupplier",
  "expected_delivery": "2026-01-01",
  "actual_delivery": "2026-01-02",
  "invoice_amount": 10000,
  "expected_amount": 10000,
  "quantity_ordered": 1000,
  "quantity_received": 300,
  "route_changed": 0,
  "temperature_breach": 0,
  "supplier_rating": 3.5,
  "response_time_hrs": 24,
  "product_category": "Textiles",
  "supplier_country": "Bangladesh"
}
```

**Expected Result:**
- ✅ `is_anomaly: true`
- ✅ `risk_type: "QUANTITY_DISCREPANCY"`
- ✅ `severity: 4 or 5`
- ✅ `logged_to_chain: true`

**Why it's fraud:** 70% of goods missing (300 vs 1000 ordered)

---

### **Test Scenario 4: Multiple Violations** 💥

**Request Body:**
```json
{
  "shipment_id": "TEST-MULTI-001",
  "supplier_id": "ShadySupplier",
  "expected_delivery": "2026-01-01",
  "actual_delivery": "2026-02-01",
  "invoice_amount": 80000,
  "expected_amount": 30000,
  "quantity_ordered": 500,
  "quantity_received": 150,
  "route_changed": 1,
  "temperature_breach": 1,
  "supplier_rating": 1.5,
  "response_time_hrs": 300,
  "product_category": "Pharmaceuticals",
  "supplier_country": "Unknown"
}
```

**Expected Result:**
- ✅ `is_anomaly: true`
- ✅ `severity: 5/5` (maximum)
- ✅ `logged_to_chain: true`
- ✅ `flags.invoice_fraud: true`
- ✅ `flags.delivery_delay: true`
- ✅ `flags.quantity_issue: true`
- ✅ `flags.route_violation: true`
- ✅ `flags.quality_breach: true`

**Why it's fraud:** ALL 5 fraud types triggered!

---

### **Test Scenario 5: Normal/Legitimate Shipment** ✅

**Request Body:**
```json
{
  "shipment_id": "TEST-NORMAL-001",
  "supplier_id": "TrustedSupplier",
  "expected_delivery": "2026-01-01",
  "actual_delivery": "2026-01-01",
  "invoice_amount": 5000,
  "expected_amount": 5000,
  "quantity_ordered": 100,
  "quantity_received": 100,
  "route_changed": 0,
  "temperature_breach": 0,
  "supplier_rating": 4.5,
  "response_time_hrs": 24,
  "product_category": "Electronics",
  "supplier_country": "US"
}
```

**Expected Result:**
- ✅ `is_anomaly: false`
- ✅ `risk_score: < 0.5`
- ✅ `logged_to_chain: false` (normal shipments NOT logged)
- ✅ `algorand_tx_id: null`

**Why it's normal:** Perfect delivery, no deviations

---

## 🔍 Verify Blockchain Transactions

### **Method 1: From API Response**
After submitting a fraudulent shipment, copy the `algorand_tx_id` from the response.

### **Method 2: View History**
**Endpoint:** `GET /history/anomalies`

Shows all detected anomalies with their blockchain TX IDs.

### **Method 3: Blockchain Explorer**
Open in browser (replace `{TX_ID}` with actual transaction ID):
```
https://lora.algokit.io/testnet/transaction/{TX_ID}
```

**What to look for:**
- ✅ **Sender/Receiver:** Your Lute wallet address (MLQIZHTER...)
- ✅ **Amount:** 0 ALGO (data logging transaction)
- ✅ **Note:** Click "View as text" → See fraud data in JSON format
- ✅ **Status:** Confirmed (green checkmark)
- ✅ **Round:** Transaction confirmed in specific block

---

## 📊 Expected Results Summary

| Test Scenario | Risk Score | Anomaly | Severity | Blockchain | Fraud Type |
|--------------|-----------|---------|----------|-----------|-----------|
| Invoice Fraud | 0.95-1.0 | ✅ True | 5/5 | ✅ Logged | INVOICE_FRAUD |
| Delivery Delay | 0.85-1.0 | ✅ True | 4-5/5 | ✅ Logged | DELIVERY_DELAY |
| Quantity Shortage | 0.90-1.0 | ✅ True | 4-5/5 | ✅ Logged | QUANTITY_DISCREPANCY |
| Multiple Violations | 1.0 | ✅ True | 5/5 | ✅ Logged | Multiple flags |
| Normal Shipment | 0.05-0.3 | ❌ False | 1/5 | ❌ Not logged | None |

---

## 🐛 Troubleshooting

### **"Connection refused to localhost:8000"**
**Fix:** Start backend:
```powershell
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

### **"LUTE_MNEMONIC not found"**
**Fix:** Check `.env` file exists at `backend/.env` with your mnemonic.

### **"Blockchain logging failed"**
**Fix:** 
1. Check internet connection (needs TestNet access)
2. Verify wallet balance: `python scripts/check_lute_wallet.py`
3. Check backend terminal for error logs

### **"Model not loaded"**
**Fix:** 
1. Ensure `backend/ml/models/isolation_forest.pkl` exists
2. Run: `python backend/ml/train_anomaly.py` to retrain if missing

---

## 🎬 Quick Demo Flow (2 minutes)

1. **Open Swagger:** http://localhost:8000/docs
2. **Test health:** `GET /health` → Should show "healthy"
3. **Submit fraud:** Use "Test Scenario 4" (multiple violations)
4. **Copy TX ID** from response
5. **Open explorer:** https://lora.algokit.io/testnet/transaction/{TX_ID}
6. **Show proof:** Transaction confirmed on blockchain!

---

## 📈 Performance Benchmarks

**From test results:**
- ✅ ML Inference: < 30ms per shipment
- ✅ Blockchain submission: 3-5 seconds (includes confirmation)
- ✅ Total API latency: < 6 seconds for fraud detection + blockchain
- ✅ Success rate: 100% (all tests passing)

---

**System Status:** 🟢 PRODUCTION READY  
**Last Test:** All tests passed  
**Blockchain:** 3 confirmed transactions on Algorand TestNet
