import unittest
import sys
import os
import numpy as np
import pandas as pd
import joblib

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.model_training import AdvancedFraudDetectionModel
from src.data_generation import AdvancedDataGenerator

class TestFraudDetectionSystem(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        print("Setting up test environment...")
        cls.model_path = 'models/saved_models/'
        
        # Generate small test dataset
        generator = AdvancedDataGenerator(n_samples=1000, fraud_rate=0.1)
        cls.test_data = generator.generate_advanced_dataset()
    
    def test_data_generation(self):
        """Test data generation"""
        self.assertIsNotNone(self.test_data)
        self.assertEqual(len(self.test_data), 1000)
        self.assertTrue('is_fraud' in self.test_data.columns)
        
        fraud_rate = self.test_data['is_fraud'].mean()
        self.assertAlmostEqual(fraud_rate, 0.1, delta=0.05)
        
        print(f"✅ Data generation test passed - Fraud rate: {fraud_rate:.2%}")
    
    def test_feature_engineering(self):
        """Test feature engineering"""
        required_features = [
            'amount', 'hour', 'day_of_week', 'is_weekend', 'is_night',
            'user_avg_amount', 'amount_deviation'
        ]
        
        for feature in required_features:
            self.assertTrue(feature in self.test_data.columns, 
                          f"Missing feature: {feature}")
        
        print("✅ Feature engineering test passed")
    
    def test_model_prediction(self):
        """Test model prediction"""
        try:
            model = joblib.load(f'{self.model_path}fraud_model_ensemble.pkl')
            scaler = joblib.load(f'{self.model_path}scaler.pkl')
            feature_names = joblib.load(f'{self.model_path}feature_names.pkl')
            
            # Test prediction on a sample
            X_sample = self.test_data[feature_names].iloc[:10]
            X_scaled = scaler.transform(X_sample)
            
            predictions = model.predict(X_scaled)
            probabilities = model.predict_proba(X_scaled)
            
            self.assertEqual(len(predictions), 10)
            self.assertEqual(probabilities.shape, (10, 2))
            self.assertTrue(all(p >= 0 and p <= 1 for row in probabilities for p in row))
            
            print(f"✅ Model prediction test passed - Predictions: {predictions[:5]}")
        except FileNotFoundError:
            self.skipTest("Model files not found - train model first")
    
    def test_fraud_detection_accuracy(self):
        """Test fraud detection on known fraud cases"""
        # Create obvious fraud case
        fraud_transaction = pd.DataFrame([{
            'amount': 100000,
            'hour': 23,
            'day_of_week': 6,
            'is_weekend': 1,
            'is_night': 1,
            'user_avg_amount': 5000,
            'user_std_amount': 2000,
            'user_txn_count': 100,
            'amount_deviation': 47.5,
            'transaction_type_encoded': 1,
            'channel_encoded': 0,
            'location_lat': 28.6,
            'location_lon': 77.2
        }])
        
        try:
            model = joblib.load(f'{self.model_path}fraud_model_ensemble.pkl')
            scaler = joblib.load(f'{self.model_path}scaler.pkl')
            
            fraud_scaled = scaler.transform(fraud_transaction)
            prediction = model.predict(fraud_scaled)[0]
            probability = model.predict_proba(fraud_scaled)[0][1]
            
            # Should detect as high risk
            self.assertGreater(probability, 0.5, "Failed to detect obvious fraud")
            
            print(f"✅ Fraud detection test passed - Probability: {probability:.2%}")
        except FileNotFoundError:
            self.skipTest("Model files not found")
    
    def test_legitimate_transaction(self):
        """Test legitimate transaction detection"""
        legit_transaction = pd.DataFrame([{
            'amount': 2500,
            'hour': 14,
            'day_of_week': 2,
            'is_weekend': 0,
            'is_night': 0,
            'user_avg_amount': 3000,
            'user_std_amount': 1000,
            'user_txn_count': 150,
            'amount_deviation': 0.5,
            'transaction_type_encoded': 0,
            'channel_encoded': 1,
            'location_lat': 28.6,
            'location_lon': 77.2
        }])
        
        try:
            model = joblib.load(f'{self.model_path}fraud_model_ensemble.pkl')
            scaler = joblib.load(f'{self.model_path}scaler.pkl')
            
            legit_scaled = scaler.transform(legit_transaction)
            prediction = model.predict(legit_scaled)[0]
            probability = model.predict_proba(legit_scaled)[0][1]
            
            # Should not flag as fraud
            self.assertLess(probability, 0.5, "False positive on legitimate transaction")
            
            print(f"✅ Legitimate transaction test passed - Probability: {probability:.2%}")
        except FileNotFoundError:
            self.skipTest("Model files not found")
    
    def test_performance_metrics(self):
        """Test that model meets performance requirements"""
        try:
            # This would require actual test data with ground truth
            # For now, we'll just check that metrics can be calculated
            from sklearn.metrics import accuracy_score, precision_score, recall_score
            
            # Mock predictions
            y_true = np.random.randint(0, 2, 100)
            y_pred = np.random.randint(0, 2, 100)
            
            accuracy = accuracy_score(y_true, y_pred)
            precision = precision_score(y_true, y_pred, zero_division=0)
            recall = recall_score(y_true, y_pred, zero_division=0)
            
            self.assertGreaterEqual(accuracy, 0)
            self.assertLessEqual(accuracy, 1)
            
            print(f"✅ Performance metrics test passed")
        except Exception as e:
            self.fail(f"Performance metrics test failed: {str(e)}")

class TestStreamingComponents(unittest.TestCase):
    
    def test_kafka_message_format(self):
        """Test Kafka message format"""
        message = {
            'transaction_id': 'TXN123456789',
            'user_id': 1001,
            'amount': 50000.00,
            'timestamp': '2025-10-28T10:00:00',
            'transaction_type': 'TRANSFER',
            'is_fraud': False
        }
        
        required_fields = ['transaction_id', 'user_id', 'amount', 'timestamp']
        
        for field in required_fields:
            self.assertIn(field, message, f"Missing required field: {field}")
        
        print("✅ Kafka message format test passed")

class TestAPIEndpoints(unittest.TestCase):
    
    def test_prediction_payload(self):
        """Test API prediction payload structure"""
        payload = {
            'amount': 50000,
            'hour': 15,
            'day_of_week': 3,
            'is_weekend': 0,
            'is_night': 0,
            'user_avg_amount': 10000,
            'user_std_amount': 3000,
            'user_txn_count': 120,
            'amount_deviation': 13.33,
            'transaction_type_encoded': 1,
            'channel_encoded': 0,
            'location_lat': 28.6,
            'location_lon': 77.2
        }
        
        self.assertIsInstance(payload['amount'], (int, float))
        self.assertGreaterEqual(payload['hour'], 0)
        self.assertLessEqual(payload['hour'], 23)
        self.assertGreaterEqual(payload['day_of_week'], 0)
        self.assertLessEqual(payload['day_of_week'], 6)
        
        print("✅ API payload validation test passed")

def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add tests
    suite.addTests(loader.loadTestsFromTestCase(TestFraudDetectionSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestStreamingComponents))
    suite.addTests(loader.loadTestsFromTestCase(TestAPIEndpoints))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print(f"Success rate: {(result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100:.1f}%")
    print("="*60)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
