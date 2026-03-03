# Real-Time Blockchain Integration with Lute Wallet

## ✅ Changes Made to Remove Hardcoding

### Backend Changes

**1. `backend/api/algorand.py` - REMOVED hardcoded signing**
- ❌ Removed: Hardcoded mnemonic loading and private key signing
- ✅ Added: `build_anomaly_transaction()` - prepares unsigned transactions for frontend
- ✅ Added: `submit_anomaly_transaction()` - submits already-signed transactions

**2. `backend/api/main.py` - NEW endpoints for real-time flow**
- Changed `/score`: Now does NOT auto-sign transactions. Just returns anomaly detection results
- ✅ Added: `POST /prepare-anomaly-tx` - Frontend requests unsigned transaction
- ✅ Added: `POST /submit-anomaly-tx` - Frontend sends back signed transaction
- Updated `/demo/seed`: No longer attempts auto-signing (demo only populates DB)

**3. `backend/api/models.py` - NEW transaction models**
- ✅ Added: `PrepareAnomalyTxRequest` and `PrepareAnomalyTxResponse`
- ✅ Added: `SubmitAnomalyTxRequest` and `SubmitAnomalyTxResponse`
- ✅ Added: `AnomalyTransactionPayload` (data embedded in blockchain note)

### Frontend Changes

**1. `src/components/AnomalySubmission.tsx` - NEW component**
- Handles the complete real-time transaction flow:
  1. User calls `/prepare-anomaly-tx` with anomaly data + their wallet address
  2. Receives unsigned transaction
  3. Uses Lute wallet's `transactionSigner` to sign it
  4. Sends signed transaction to `/submit-anomaly-tx`
  5. Returns TX ID on success

---

## 🔄 Real-Time Transaction Flow with Lute Wallet

```
User (Lute Wallet) → Frontend → Backend → Algorand TestNet
    ↓
1. User detects anomaly, clicks "Log to Blockchain"
    ↓
2. Frontend calls: POST /prepare-anomaly-tx
   └─ Backend returns unsigned transaction (base64)
    ↓
3. Frontend calls: wallet.sign(unsignedTxn)
   └─ Lute Wallet shows signature request to user
   └─ User approves in wallet UI
    ↓
4. Frontend calls: POST /submit-anomaly-tx with signed transaction
    ↓
5. Backend submits to Algorand TestNet
    ↓
6. ✅ TX ID returned to frontend
    ↓
7. Frontend shows: "View on Explorer" link
```

---

## 🚀 How to Use

### Step 1: Set Up Lute Wallet on TestNet

1. Go to: https://lute.app
2. Create a new account (or import existing)
3. Switch to **TestNet** network
4. Fund it from: https://lora.algokit.io/testnet/fund
   - Paste your Lute wallet address
   - Get test ALGOs
5. Keep this tab open alongside your app

### Step 2: Update Your `.env` (Optional - Not Required Anymore!)

The backend NO LONGER needs `ALGORAND_MNEMONIC` hardcoded!

Only needed for network configuration:
```bash
# .env - Only network endpoints, NO wallet mnemonics!
ALGOD_SERVER="https://testnet-api.algonode.cloud"
ALGOD_TOKEN=""
```

### Step 3: Start Backend & Frontend

**Backend:**
```bash
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

**Frontend:**
```bash
cd SIT_HACKATHON/projects/SIT_HACKATHON-frontend
npm run dev
```

### Step 4: Test Real-Time Flow

1. **Option A: Score a Single Shipment**
   ```bash
   # Call the API to score a shipment
   curl -X POST http://localhost:8000/score \
     -H "Content-Type: application/json" \
     -d '{
       "shipment_id": "TEST-001",
       "supplier_id": "BadSupplier",
       "expected_delivery": "2026-01-01",
       "actual_delivery": "2026-03-01",
       "invoice_amount": 20000,
       "expected_amount": 5000,
       "quantity_ordered": 200,
       "quantity_received": 0,
       "route_changed": 1,
       "temperature_breach": 1,
       "supplier_rating": 1.0,
       "response_time_hrs": 200,
       "product_category": "Pharma",
       "supplier_country": "CN"
     }'
   ```

2. **Option B: Seed Demo Data**
   ```bash
   curl -X POST http://localhost:8000/demo/seed
   ```
   - Populates 5 demo shipments (3 anomalies)
   - View at: http://localhost:8000/docs → `/history/anomalies`

3. **In Frontend UI:**
   - Click "Wallet Connection" → Select "Connect Lute"
   - Lute wallet opens, approve connection
   - See detected anomalies
   - Click "📝 Sign & Log to Blockchain"
   - Lute wallet shows: "Sign Transaction?"
   - Approve in Lute UI
   - ✅ TX submitted to Algorand!

---

## 🎯 Key Improvements

| What | Before | After |
|------|--------|-------|
| Wallet | Hardcoded mnemonic in `.env` | Real Lute wallet in browser |
| TX Signing | Backend signs automatically | User signs in wallet UI |
| User Control | User unaware of blockchain | User approves each submission |
| Real-Time | Mock transactions | Real Algorand TestNet |
| Multiple Wallets | Only mnemonic-based | Lute, Pera, Defly, Exodus |

---

## 🔧 Integration with Existing Components

### View Anomalies in Frontend

```tsx
// In any component using `useEffect`:
const [anomalies, setAnomalies] = useState([])

useEffect(() => {
  fetch('http://localhost:8000/history/anomalies')
    .then(r => r.json())
    .then(setAnomalies)
}, [])

// Then render AnomalySubmission for each:
{anomalies.map(item => (
  <AnomalySubmission
    key={item.shipment_id}
    shipmentId={item.shipment_id}
    riskScore={item.risk_score}
    severity={item.severity}
    riskType={item.risk_type}
    explanation={item.explanation}
    onSuccess={(txId) => {
      console.log('Logged to blockchain:', txId)
    }}
  />
))}
```

### Create a Dashboard Page

1. Create `src/pages/Dashboard.tsx`
2. Fetch anomalies from `/history/anomalies`
3. Use `AnomalySubmission` component for each
4. Show blockchain TX IDs

---

## 📊 API Endpoints (Updated)

| Endpoint | Method | Purpose | Old Behavior | New Behavior |
|----------|--------|---------|--------------|--------------|
| `/score` | POST | Score shipment | Auto-submitted to blockchain | Returns score only |
| `/prepare-anomaly-tx` | POST | ✨ NEW | - | Builds unsigned TX |
| `/submit-anomaly-tx` | POST | ✨ NEW | - | Submits signed TX |
| `/history` | GET | All shipments | Shows TX IDs from auto-signing | Shows TX IDs from user signing |
| `/history/anomalies` | GET | Anomaly list | Included mock TXs | Shows pending/submitted TXs |
| `/demo/seed` | POST | Demo data | Auto-submitted all TXs | No TX submission (demo only) |

---

## ❌ What Was Removed

1. ❌ `backend/api/algorand.py`: 
   - Removed `_is_configured()` - no longer checking for mnemonic
   - Removed `_mock_tx_id()` - no more fake TX IDs
   - Removed `log_anomaly_to_algorand()` - replaced with two-step flow

2. ❌ Backend `.env`:
   - No longer needs `ALGORAND_MNEMONIC`
   - No longer needs `ALGORAND_SENDER`
   - No longer needs `ALGORAND_RECEIVER`

3. ❌ Frontend:
   - App.tsx still has Lute as option (good!)
   - No changes needed to existing wallet infrastructure

---

## 🐛 Troubleshooting

### "Wallet signature rejected"
- ✅ User clicked "Reject" in Lute wallet
- ✅ Try again and click "Approve"

### "Failed to submit transaction"
- Check backend is running: `http://localhost:8000/docs`
- Check Lute has TestNet selected (not MainNet)
- Check Lute wallet has enough ALGO (testnet faucet)

### "Unsigned transaction decode error"
- Browser encoding issue with base64
- Clear browser cache and reload

### No TXs appearing on block explorer
- TestNet is slower (5-10 seconds)
- Visit: `https://lora.algokit.io/testnet/transaction/{TX_ID}`

---

## ✨ What's Next

1. **Dashboard Page**: Create a view showing:
   - List of anomalies from `/history/anomalies`
   - Click to sign & submit each one
   
2. **Enhanced UI**: Show real-time TX status:
   - ⏳ Pending
   - ✅ Confirmed
   - 🔗 Block explorer link

3. **Batch Submissions**: Sign multiple anomalies in one go

4. **Mobile Support**: Works with mobile Lute/Pera wallets too!

---

## 📚 References

- **Lute Wallet**: https://lute.app
- **Algorand TestNet Faucet**: https://lora.algokit.io/testnet/fund
- **use-wallet Library**: https://github.com/TxnLab/use-wallet
- **Algorand SDK**: https://py.algorand.foundation/
