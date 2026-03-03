# AI-Powered Supply Chain Risk Monitor
**Hackathon: 16 hours | Stack: Python + FastAPI + Algorand + React**

## Overview
Ingests shipment events, runs Isolation Forest anomaly detection, creates risk alerts, writes approved alerts as SHA-256 hashes onto Algorand testnet via a Beaker smart contract, and displays everything on a role-based React dashboard.

---

## Folder Structure
```
supply-chain-risk-monitor/
├── backend/
│   ├── app.py                  # FastAPI entry point
│   ├── config.py               # Pydantic settings from .env
│   ├── database.py             # SQLAlchemy + SQLite
│   ├── routers/                # auth, shipments, events, alerts, public
│   ├── models/                 # ORM: Shipment, ShipmentEvent, Alert, User
│   ├── schemas/                # Pydantic request/response schemas
│   ├── services/
│   │   ├── risk_engine.py      # Calls inference.py, creates Alert records
│   │   └── algorand_service.py # Submits alert hash to Algorand
│   ├── ml/
│   │   ├── feature_engineering.py
│   │   ├── train_anomaly.py
│   │   ├── inference.py        # score_shipment(dict) -> dict
│   │   ├── data/               # synthetic_shipments.csv
│   │   └── artifacts/          # isolation_forest_v1.pkl
│   └── algorand/
│       ├── contract.py         # Beaker smart contract: RiskAlertLogger
│       └── deploy.py           # AlgoKit deployment script
└── frontend/
    └── src/
        ├── services/api.js     # Axios + JWT interceptor
        ├── pages/              # Login, SupplierDashboard, DistributorDashboard, PublicVerifier
        └── components/         # AlertCard, RiskChart
```

---

## Key Interfaces

### ML Inference (ONLY function backend calls)
```python
from ml.inference import score_shipment
result = score_shipment(shipment_dict)
# returns: {
#   risk_score: float[0-1],
#   severity: int[1-5],
#   is_anomaly: bool,
#   risk_type: str,
#   triggered_rules: list[str],
#   model_version: str
# }
```

### Severity Scale
- **1** = Informational (no alert)
- **2** = Low
- **3** = Medium
- **4** = High
- **5** = Critical

### Alert Approval Flow
```
POST /alerts/{id}/approve 
→ risk_engine 
→ algorand_service.py
→ SHA-256 hash logged on Algorand testnet 
→ tx_id stored on alert record
```

---

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/token` | Login → JWT | None |
| POST | `/shipments/` | Create shipment | SUPPLIER+ |
| GET | `/shipments/{id}` | Get shipment + alerts | SUPPLIER+ |
| POST | `/events/{shipment_id}` | Ingest event → triggers ML | SUPPLIER+ |
| GET | `/alerts/` | List alerts | DISTRIBUTOR+ |
| GET | `/alerts/{id}` | Single alert with tx_id | DISTRIBUTOR+ |
| POST | `/alerts/{id}/approve` | Write to Algorand | ADMIN |
| GET | `/public/verify/{tx_id}` | Verify alert on-chain | None |
| GET | `/health` | Health check | None |

---

## Roles & Permissions
- **SUPPLIER**: Create shipments/events, see own shipments
- **DISTRIBUTOR**: View all alerts, filter by severity/type
- **ADMIN**: Approve alerts (triggers on-chain write)

---

## ML Model

**Algorithm**: IsolationForest(n_estimators=200, contamination=0.08, random_state=42)

**Training Data**: 
- DataCo Smart Supply Chain CSV (180K rows, Kaggle)
- Synthetic shipments from `synthetic_shipments.csv`

**Features**:
- `delivery_delay_days`
- `invoice_deviation`
- `quantity_mismatch`
- `route_changed`
- `temperature_breach`
- `ship_to_pickup_lag_hours`
- `status_age_hours`
- `value_usd`

**Artifact** (`ml/artifacts/isolation_forest_v1.pkl`):
```python
{
  "model": IsolationForest instance,
  "scaler": StandardScaler instance,
  "encoders": dict of categorical encoders,
  "score_min": float,
  "score_max": float,
  "model_version": str
}
```

---

## Business Rules (fire alongside ML score)

| Rule | Condition |
|------|-----------|
| `SIGNIFICANT_DELAY` | delay_days > 5 |
| `CRITICAL_DELAY` | delay_days > 14 |
| `HIGH_VALUE_CUSTOMS` | value_usd > 100K AND not customs_cleared |
| `STATUS_STALL` | status_age_hours > 72 AND num_status_changes <= 1 |
| `LATE_PICKUP` | ship_to_pickup_lag_hours > 72 |
| `EXTREME_VALUE` | value_usd > 500K |

---

## Algorand Integration

**Network**: Testnet (algonode.io — free, no signup)
**Framework**: Beaker + PyTEAL
**Contract**: `RiskAlertLogger` — stores alert hash in box keyed by `alert_hash`

**URLs**:
- Node: `https://testnet-api.algonode.cloud`
- Indexer: `https://testnet-idx.algonode.cloud`

**Configuration**: 
- `ALGORAND_APP_ID` in .env
- `ALGORAND_SIGNER_MNEMONIC` in .env

---

## Environment Variables (.env)

```env
# Auth
APP_SECRET_KEY=<random-secret>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Database
DATABASE_URL=sqlite:///./supply_chain.db

# Algorand
ALGORAND_NODE_URL=https://testnet-api.algonode.cloud
ALGORAND_INDEXER_URL=https://testnet-idx.algonode.cloud
ALGORAND_APP_ID=<app-id>
ALGORAND_SIGNER_MNEMONIC=<25-word-mnemonic>

# ML
MODEL_PATH=ml/artifacts/isolation_forest_v1.pkl
ANOMALY_THRESHOLD_HIGH=0.85
ANOMALY_THRESHOLD_MEDIUM=0.70
ANOMALY_THRESHOLD_LOW=0.55
```

---

## Frontend

**Framework**: React + Vite
**Styling**: Tailwind CSS (utility classes only)
**Charts**: Recharts
**HTTP**: Axios with JWT interceptor in `src/services/api.js`

**Severity Colors**:
- 1 = gray
- 2 = blue
- 3 = amber
- 4 = red
- 5 = purple

---

## Code Conventions

1. **Never import settings directly from `os.environ`** — always use `config.py` Settings instance
2. **Never write raw SQL** — always use SQLAlchemy ORM
3. **`score_shipment()` is the ONLY function backend code calls from ML layer**
4. **Alert hashes**: SHA-256 of JSON-serialised alert fields with `sort_keys=True`
5. **JWT tokens**: 1440 minutes (24 hours) expiry
6. **Database**: SQLite for hackathon → migrate to Postgres for production

---

## Key Implementation Notes

### Alert Hash Generation
```python
import hashlib
import json
alert_fields = {...}
hash_str = hashlib.sha256(
    json.dumps(alert_fields, sort_keys=True).encode()
).hexdigest()
```

### Flow on Event Ingestion
1. POST `/events/{shipment_id}` receives event
2. Extract shipment features
3. Call `score_shipment(features)` → get risk_score, severity, triggered_rules
4. Auto-create Alert record with `is_approved=False`
5. If severity >= CRITICAL, optional auto-approval
6. User approves → computes hash, writes to Algorand, stores tx_id

### Flow on Approval
1. Calculate SHA-256 hash of alert JSON
2. Call `algorand_service.submit_alert_hash(hash, alert_id)`
3. Beaker contract stores hash in box
4. Return tx_id to frontend
5. Store tx_id on Alert.tx_id in database

---

## Testing Checklists

- [ ] ML inference returns correct schema
- [ ] Business rules fire on synthetic data
- [ ] Severity mapping works (1-5)
- [ ] SQLAlchemy models persist correctly
- [ ] JWT tokens work with expiry
- [ ] Algorand testnet accepts alert hash writes
- [ ] Public verify endpoint checks Algorand box
- [ ] Role-based access works on all endpoints
- [ ] Frontend displays alerts by role
- [ ] Risk chart renders anomaly data

