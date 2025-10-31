import time
import random
import requests
import json
from datetime import datetime
import numpy as np  # Added this!

class RealtimeTransactionSimulator:
    """Simulates real-time UPI transactions"""
    
    def __init__(self, api_url="http://localhost:8000/predict"):
        self.api_url = api_url
        self.transaction_count = 0
        self.fraud_detected = 0
        self.running = False
        
    def generate_realistic_transaction(self):
        """Generate a realistic transaction based on patterns"""
        hour = datetime.now().hour
        day_of_week = datetime.now().weekday()
        is_weekend = 1 if day_of_week >= 5 else 0
        is_night = 1 if hour >= 22 or hour <= 6 else 0
        
        # Simulate different user profiles
        user_profiles = [
            # Regular user
            {
                'user_avg_amount': random.uniform(2000, 10000),
                'user_std_amount': random.uniform(500, 3000),
                'user_txn_count': random.randint(50, 500),
                'fraud_probability': 0.01  # 1% chance of fraud
            },
            # High-value user
            {
                'user_avg_amount': random.uniform(20000, 50000),
                'user_std_amount': random.uniform(5000, 15000),
                'user_txn_count': random.randint(100, 1000),
                'fraud_probability': 0.02  # 2% chance
            },
            # New user (higher fraud risk)
            {
                'user_avg_amount': random.uniform(1000, 5000),
                'user_std_amount': random.uniform(200, 1000),
                'user_txn_count': random.randint(1, 20),
                'fraud_probability': 0.05  # 5% chance
            }
        ]
        
        profile = random.choice(user_profiles)
        is_fraud_attempt = random.random() < profile['fraud_probability']
        
        if is_fraud_attempt:
            # Fraud characteristics: high amount, unusual time, high deviation
            amount = random.uniform(50000, 150000)
            transaction_type = random.choice([1, 2])  # TRANSFER or CASH_OUT
            amount_deviation = random.uniform(10, 50)
        else:
            # Normal transaction - FIXED: Using numpy for lognormal
            mean_log = np.log(profile['user_avg_amount'])
            amount = np.random.lognormal(mean=mean_log, sigma=0.5)
            amount = max(100, min(amount, profile['user_avg_amount'] * 3))  # Cap amount
            transaction_type = random.choice([0, 1, 3, 4])
            amount_deviation = abs(amount - profile['user_avg_amount']) / (profile['user_std_amount'] + 1)
        
        transaction = {
            'transaction_id': f'TXN{int(time.time() * 1000)}',
            'timestamp': datetime.now().isoformat(),
            'amount': round(amount, 2),
            'hour': hour,
            'day_of_week': day_of_week,
            'is_weekend': is_weekend,
            'is_night': is_night,
            'user_avg_amount': profile['user_avg_amount'],
            'user_std_amount': profile['user_std_amount'],
            'user_txn_count': profile['user_txn_count'],
            'amount_deviation': round(amount_deviation, 2),
            'transaction_type_encoded': transaction_type,
            'channel_encoded': random.choice([0, 1, 2, 3]),
            'location_lat': round(random.uniform(8.4, 35.5), 4),
            'location_lon': round(random.uniform(68.7, 97.4), 4),
            'is_actual_fraud': is_fraud_attempt
        }
        
        return transaction
    
    def check_transaction(self, transaction):
        """Send transaction to API for fraud detection"""
        try:
            # Extract only the features needed for prediction
            features = {
                'amount': transaction['amount'],
                'hour': transaction['hour'],
                'day_of_week': transaction['day_of_week'],
                'is_weekend': transaction['is_weekend'],
                'is_night': transaction['is_night'],
                'user_avg_amount': transaction['user_avg_amount'],
                'user_std_amount': transaction['user_std_amount'],
                'user_txn_count': transaction['user_txn_count'],
                'amount_deviation': transaction['amount_deviation'],
                'transaction_type_encoded': transaction['transaction_type_encoded'],
                'channel_encoded': transaction['channel_encoded'],
                'location_lat': transaction['location_lat'],
                'location_lon': transaction['location_lon']
            }
            
            response = requests.post(self.api_url, json=features, timeout=5)
            result = response.json()
            
            return {
                **transaction,
                'prediction': result
            }
        except requests.exceptions.ConnectionError:
            print("❌ API Error: Cannot connect to API. Make sure it's running on port 8000")
            return None
        except Exception as e:
            print(f"❌ API Error: {e}")
            return None
    
    def start_stream(self, transactions_per_second=2):
        """Start generating real-time transactions"""
        self.running = True
        print("="*70)
        print("🔴 REAL-TIME UPI FRAUD DETECTION - LIVE STREAM")
        print("="*70)
        print(f"⚡ Generating {transactions_per_second} transactions per second")
        print(f"🌐 Checking against API: {self.api_url}")
        print(f"📊 Dashboard: http://localhost:5000")
        print()
        print("Press CTRL+C to stop")
        print("="*70)
        print()
        
        try:
            while self.running:
                # Generate transaction
                transaction = self.generate_realistic_transaction()
                self.transaction_count += 1
                
                # Check for fraud
                result = self.check_transaction(transaction)
                
                if result:
                    pred = result['prediction']
                    is_fraud = pred['is_fraud']
                    
                    if is_fraud:
                        self.fraud_detected += 1
                    
                    # Display result
                    status = "🚨 FRAUD" if is_fraud else "✅ SAFE"
                    fraud_prob = pred['fraud_probability']
                    
                    print(f"{status} | TXN #{self.transaction_count:05d} | "
                          f"₹{transaction['amount']:,.2f} | "
                          f"Prob: {fraud_prob*100:.1f}% | "
                          f"Risk: {pred['risk_level']:6s} | "
                          f"Time: {datetime.now().strftime('%H:%M:%S')}")
                    
                    # Alert on high-risk fraud
                    if is_fraud and pred['risk_level'] == 'HIGH':
                        print(f"     🚨 HIGH RISK ALERT: {pred['recommendation']}")
                        print(f"     📧 Alert sent to security team")
                        print()
                else:
                    print(f"⚠️  TXN #{self.transaction_count:05d} | API unavailable - skipping")
                
                # Wait before next transaction
                time.sleep(1.0 / transactions_per_second)
                
        except KeyboardInterrupt:
            print("\n\n⏹️  Stopping real-time stream...")
            self.running = False
            self.show_summary()
    
    def show_summary(self):
        """Show summary statistics"""
        fraud_rate = (self.fraud_detected / self.transaction_count * 100) if self.transaction_count > 0 else 0
        
        print("\n" + "="*70)
        print("📊 SESSION SUMMARY")
        print("="*70)
        print(f"Total Transactions: {self.transaction_count:,}")
        print(f"Fraud Detected: {self.fraud_detected:,}")
        print(f"Fraud Rate: {fraud_rate:.2f}%")
        print(f"Safe Transactions: {self.transaction_count - self.fraud_detected:,}")
        print("="*70)

if __name__ == "__main__":
    simulator = RealtimeTransactionSimulator()
    simulator.start_stream(transactions_per_second=2)  # 2 transactions per second
