from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import os
import sys
import time

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from src.utils.database import DatabaseManager
from src.utils.alerting import AlertingSystem

app = FastAPI(title="UPI Fraud Detection API - Production", version="2.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load model
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(os.path.dirname(script_dir))
model_path = os.path.join(project_root, 'models', 'saved_models')

print("🤖 Loading fraud detection model...")
try:
    model = joblib.load(os.path.join(model_path, 'fraud_model_ensemble.pkl'))
    scaler = joblib.load(os.path.join(model_path, 'scaler.pkl'))
    feature_names = joblib.load(os.path.join(model_path, 'feature_names.pkl'))
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    model = None
    scaler = None
    feature_names = None

# Initialize components
try:
    db_manager = DatabaseManager()
    print("✅ Database initialized!")
except Exception as e:
    print(f"⚠️ Database initialization warning: {e}")
    db_manager = None

try:
    alert_system = AlertingSystem()
    print("✅ Alert system initialized!")
except Exception as e:
    print(f"⚠️ Alert system warning: {e}")
    alert_system = None

class Transaction(BaseModel):
    amount: float
    hour: int
    day_of_week: int
    is_weekend: int
    is_night: int
    user_avg_amount: float
    user_std_amount: float
    user_txn_count: int
    amount_deviation: float
    transaction_type_encoded: int
    channel_encoded: int
    location_lat: float
    location_lon: float
    user_id: str = "USER_001"
    transaction_id: str = None

@app.get("/")
def read_root():
    return {
        "message": "UPI Fraud Detection API - Production Ready",
        "version": "2.0.0",
        "status": "running",
        "features": {
            "model_loaded": model is not None,
            "database_enabled": db_manager is not None,
            "alerts_enabled": alert_system is not None
        }
    }

@app.post("/predict")
def predict_fraud(transaction: Transaction):
    """Predict fraud with database storage and alerts"""
    
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Prepare features
        features_dict = transaction.dict()
        features = pd.DataFrame([features_dict], columns=feature_names)
        features_scaled = scaler.transform(features)
        
        # Predict
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0][1]
        
        risk_level = "HIGH" if probability > 0.8 else "MEDIUM" if probability > 0.5 else "LOW"
        
        result = {
            "is_fraud": bool(prediction),
            "fraud_probability": float(probability),
            "fraud_percentage": f"{probability * 100:.2f}%",
            "risk_level": risk_level,
            "recommendation": "🚨 Block transaction and alert user" if prediction == 1 else "✅ Proceed with transaction",
            "confidence": float(probability) if prediction == 1 else float(1 - probability)
        }
        
        # Save to database
        if db_manager:
            try:
                txn_id = transaction.transaction_id or f"TXN{int(time.time() * 1000)}"
                db_data = {
                    'transaction_id': txn_id,
                    'user_id': transaction.user_id,
                    'amount': transaction.amount,
                    'is_fraud': result['is_fraud'],
                    'fraud_probability': result['fraud_probability'],
                    'risk_level': result['risk_level']
                }
                db_manager.save_transaction(db_data)
                print(f"✅ Transaction saved: {txn_id}")
            except Exception as db_error:
                print(f"⚠️ Database error: {db_error}")
        
        # Trigger alerts
        if result['is_fraud'] and alert_system:
            try:
                alert_system.trigger_fraud_alert(features_dict, result)
            except Exception as alert_error:
                print(f"⚠️ Alert error: {alert_error}")
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/batch_predict")
def batch_predict(transactions: list[Transaction]):
    """Predict multiple transactions at once"""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    results = []
    for txn in transactions:
        try:
            result = predict_fraud(txn)
            results.append(result)
        except Exception as e:
            results.append({"error": str(e)})
    
    return {
        "total": len(transactions),
        "processed": len(results),
        "results": results
    }

@app.get("/stats")
def get_stats():
    """Get fraud statistics"""
    if db_manager:
        try:
            stats = db_manager.get_fraud_statistics()
            return {
                **stats,
                "model_version": "v2.0",
                "model_type": "Ensemble (RF + XGBoost + LightGBM + CatBoost)"
            }
        except Exception as e:
            return {
                "error": str(e),
                "message": "Statistics temporarily unavailable"
            }
    else:
        return {
            "message": "Database not configured",
            "model_version": "v2.0"
        }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "components": {
            "api": "running",
            "model": "loaded" if model else "not loaded",
            "database": "connected" if db_manager else "disabled",
            "alerts": "enabled" if alert_system else "disabled"
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*70)
    print("🚀 Starting Production Fraud Detection API")
    print("="*70)
    print(f"📍 API: http://localhost:8000")
    print(f"📍 Docs: http://localhost:8000/docs")
    print(f"📍 Health: http://localhost:8000/health")
    print("="*70)
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
