from kafka import KafkaConsumer, KafkaProducer
import json
import joblib
import pandas as pd
import numpy as np

class RealTimeFraudDetector:
    def __init__(self, model_path='models/saved_models/'):
        print("🤖 Loading fraud detection model...")
        self.model = joblib.load(f'{model_path}fraud_model_ensemble.pkl')
        self.scaler = joblib.load(f'{model_path}scaler.pkl')
        self.feature_names = joblib.load(f'{model_path}feature_names.pkl')
        
        self.consumer = KafkaConsumer(
            'payment-transactions',
            bootstrap_servers='localhost:9092',
            value_deserializer=lambda v: json.loads(v.decode('utf-8')),
            group_id='fraud-detection-group'
        )
        
        self.producer = KafkaProducer(
            bootstrap_servers='localhost:9092',
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        
        print("✅ Fraud detector initialized!\n")
        
    def extract_features(self, transaction):
        """Extract features from transaction"""
        # Mock user statistics (in production, fetch from database)
        features = {
            'amount': transaction['amount'],
            'hour': transaction['hour'],
            'day_of_week': transaction['day_of_week'],
            'is_weekend': 1 if transaction['day_of_week'] >= 5 else 0,
            'is_night': 1 if transaction['hour'] >= 22 or transaction['hour'] <= 6 else 0,
            'user_avg_amount': 15000,  # Mock
            'user_std_amount': 5000,   # Mock
            'user_txn_count': 100,     # Mock
            'amount_deviation': abs(transaction['amount'] - 15000) / 5000,
            'transaction_type_encoded': ['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN'].index(transaction['transaction_type']),
            'channel_encoded': ['mobile_app', 'web', 'pos', 'atm'].index(transaction['channel']),
            'location_lat': transaction['location_lat'],
            'location_lon': transaction['location_lon']
        }
        
        return pd.DataFrame([features], columns=self.feature_names)
    
    def predict(self, transaction):
        """Predict fraud probability"""
        features = self.extract_features(transaction)
        features_scaled = self.scaler.transform(features)
        
        prediction = self.model.predict(features_scaled)[0]
        probability = self.model.predict_proba(features_scaled)[0][1]
        
        return prediction, probability
    
    def start_detection(self):
        """Start real-time fraud detection"""
        print("🔍 Starting real-time fraud detection...\n")
        
        try:
            for message in self.consumer:
                transaction = message.value
                prediction, probability = self.predict(transaction)
                
                result = {
                    **transaction,
                    'fraud_prediction': int(prediction),
                    'fraud_probability': float(probability),
                    'risk_level': 'HIGH' if probability > 0.8 else 'MEDIUM' if probability > 0.5 else 'LOW'
                }
                
                # Send to appropriate topic
                if prediction == 1:
                    self.producer.send('fraud-alerts', value=result)
                    print(f"🚨 FRAUD ALERT | TXN: {transaction['transaction_id']} | Probability: {probability:.2%}")
                else:
                    self.producer.send('fraud-predictions', value=result)
                    print(f"✅ Legitimate | TXN: {transaction['transaction_id']} | Probability: {probability:.2%}")
                    
        except KeyboardInterrupt:
            print("\n⏹️  Stopping fraud detector...")
            self.consumer.close()
            self.producer.close()

if __name__ == "__main__":
    detector = RealTimeFraudDetector()
    detector.start_detection()
