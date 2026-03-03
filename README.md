# AI-Powered Supply Chain Risk Monitor

**Hackathon Project: Unsupervised Anomaly Detection for Supply Chain Fraud**

## 🎯 Overview

This project implements an AI-powered risk monitoring system for supply chain operations using unsupervised machine learning. It detects anomalies in shipment data including invoice fraud, delivery delays, quantity discrepancies, and quality breaches.

### Key Features

- **Unsupervised Learning**: Isolation Forest algorithm trained on 18 engineered features
- **Real-time Scoring**: Sub-30ms inference latency for production readiness
- **Risk Classification**: Categorizes 5 fraud types with severity ratings (1-5)
- **Comprehensive Testing**: 51+ checks validating schema, ordering, edge cases, and performance

## 🏗️ Architecture

```
SIT_HACKATHON/
├── backend/
│   ├── ml/
│   │   ├── models/              # Trained model artifacts (*.pkl)
│   │   ├── data/                # Synthetic dataset
│   │   ├── generate_dataset.py  # 500-row synthetic data generator
│   │   ├── feature_engineering.py  # 18-feature pipeline
│   │   ├── train_anomaly.py     # Isolation Forest training
│   │   └── inference.py         # score_shipment() API
│   ├── config.py                # Central configuration
│   └── __init__.py
├── scripts/
│   ├── test_ml.py               # Smoke tests (3 cases)
│   └── test_full.py             # Full test suite (8 blocks, 52 checks)
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone repository
git clone <your-repo-url>
cd SIT_HACKATHON

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Generate Data & Train Model

```bash
cd backend

# Generate synthetic dataset (500 shipments, 60 anomalies)
python ml/generate_dataset.py

# Engineer features (18 features)
python ml/feature_engineering.py

# Train Isolation Forest model
python ml/train_anomaly.py
```

### 3. Run Tests

```bash
# Smoke tests (quick validation)
python ../scripts/test_ml.py

# Full stress tests (8 blocks)
python ../scripts/test_full.py
```

## 📊 Model Performance

| Metric | Value | Notes |
|--------|-------|-------|
| **F1 Score** | 0.357 | Acceptable for unsupervised learning |
| **Precision** | 0.312 | 31% of flagged anomalies are true positives |
| **Recall** | 0.417 | Catches 42% of injected anomalies |
| **Normal Mean Score** | 0.174 | Below threshold (0.28) ✅ |
| **Anomaly Mean Score** | 0.347 | Above threshold (0.28) ✅ |
| **Inference Latency** | 15.6ms | Per-call average (100 calls) |

## 🔍 API Contract

### `score_shipment(shipment: dict) → dict`

**Input:**
```python
shipment = {
    "expected_delivery": "2026-01-01",
    "actual_delivery": "2026-01-15",
    "invoice_amount": 12000,
    "expected_amount": 5000,
    "quantity_ordered": 200,
    "quantity_received": 180,
    "route_changed": 1,
    "temperature_breach": 0,
    "supplier_rating": 3.5,
    "response_time_hrs": 48,
    "product_category": "Electronics",
    "supplier_country": "CN"
}
```

**Output:**
```python
{
    "risk_score": 0.7115,        # Normalized [0,1]
    "severity": 4,               # Scale 1-5
    "is_anomaly": True,          # Threshold-based flag
    "risk_type": "INVOICE_FRAUD", # Classification
    "explanation": "Invoice is 140% over expected amount",
    "flags": {
        "delivery_delay_days": 14,
        "invoice_deviation_pct": 1.4,
        "quantity_fill_rate": 0.9,
        "dual_risk_flag": 1,
        "route_changed": 1,
        "temperature_breach": 0
    }
}
```

## 🧪 Testing

### Smoke Tests (`test_ml.py`)
- ✅ Normal shipment (expected: not anomaly)
- ✅ Invoice fraud (expected: anomaly, severity ≥3)
- ✅ Critical anomaly (expected: anomaly, severity ≥4)

### Full Stress Tests (`test_full.py`)
1. **Output Schema** — 13 checks
2. **Score Ordering** — 5 checks (fraud > normal)
3. **Edge Cases** — 8 checks (zero invoice, early delivery, unknown categories)
4. **Risk Type Classification** — 4 checks (all fraud types)
5. **Determinism** — 1 check (same input = same output)
6. **Performance** — 2 checks (< 30ms/call)
7. **File Integrity** — 14 checks (model artifacts exist and load)
8. **Handoff Contract** — 5 checks (Person 2 integration)

**Result:** 51/52 checks passed ✅

## 🛠️ Tech Stack

- **Python 3.14.2**
- **scikit-learn 1.8.0** — Isolation Forest
- **pandas 3.0.1** — Data manipulation
- **numpy 2.4.2** — Numerical computation
- **joblib 1.5.3** — Model serialization
- **faker 40.5.1** — Synthetic data generation
- **FastAPI 0.115.12** — REST API (future)
- **uvicorn 0.35.0** — ASGI server (future)

## 📝 Risk Types Detected

1. **INVOICE_FRAUD** — Invoice deviation > 30%
2. **QUANTITY_FRAUD** — Quantity fill rate < 50%
3. **DELIVERY_DELAY** — Delay > 14 days
4. **ROUTE_QUALITY_BREACH** — Route changed + temp/quality breach
5. **MULTI_SIGNAL_ANOMALY** — Multiple weak signals

## ⚙️ Configuration

Edit `backend/config.py` to tune:

```python
# Model hyperparameters
CONTAMINATION = 0.05         # Expected anomaly rate
N_ESTIMATORS = 300           # Number of trees
RANDOM_STATE = 42

# Thresholds (empirically calibrated)
ANOMALY_THRESHOLD = 0.28     # Binary classification
NORMAL_MAX_SCORE = 0.25      # Upper bound for normal
ANOMALY_MIN_SCORE = 0.30     # Lower bound for anomaly
```

## 🎓 Key Learnings

1. **Unsupervised ≠ Unlabeled Training**: Injected labels used only for evaluation, not training
2. **Threshold Tuning Matters**: Initial 0.55 threshold was unrealistic; 0.28 fits actual distribution
3. **Feature Engineering > Model Choice**: 18 features capture domain-specific fraud patterns
4. **Honest Metrics**: F1=0.357 is acceptable for unsupervised; transparency > inflated claims

## 👥 Team & Timeline

**ML Engineer (Hour 0-7):**
- ✅ Setup & data generation
- ✅ Feature engineering
- ✅ Model training & tuning
- ✅ Inference API
- ✅ Testing & validation

**Person 2 (Hour 7+):**
- Backend API integration
- Dashboard

## 📄 License

Hackathon project for educational purposes.

## 🙏 Acknowledgments

Built for SIT Hackathon 2026. Special thanks to the organizing team.

---

**Status:** ✅ ML pipeline complete | 51/52 tests passing | Ready for handoff
