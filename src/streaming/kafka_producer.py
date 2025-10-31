from kafka import KafkaProducer
import json
import time
import random
from datetime import datetime

class TransactionProducer:
    def __init__(self, bootstrap_servers='localhost:9092'):
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        
    def generate_transaction(self):
        """Generate a realistic transaction"""
        is_fraud = random.random() < 0.02
        
        transaction = {
            'transaction_id': f'TXN{random.randint(1000000000, 9999999999)}',
            'user_id': random.randint(1000, 50000),
            'merchant_id': random.randint(100, 5000),
            'amount': random.uniform(5000, 150000) if is_fraud else random.lognormal(7, 2),
            'timestamp': datetime.now().isoformat(),
            'device_id': f'DEV{random.randint(1000, 99999)}',
            'location_lat': random.uniform(8.4, 35.5),
            'location_lon': random.uniform(68.7, 97.4),
            'transaction_type': random.choice(['TRANSFER', 'CASH_OUT']) if is_fraud else random.choice(['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN']),
            'channel': random.choice(['mobile_app', 'web', 'pos', 'atm']),
            'hour': datetime.now().hour,
            'day_of_week': datetime.now().weekday(),
            'is_actual_fraud': is_fraud  # For testing purposes only
        }
        
        return transaction
    
    def start_streaming(self, topic='payment-transactions', rate_per_second=10):
        """Start streaming transactions"""
        print(f"🚀 Starting transaction stream to topic '{topic}'...")
        print(f"📊 Rate: {rate_per_second} transactions/second\n")
        
        try:
            while True:
                transaction = self.generate_transaction()
                self.producer.send(topic, value=transaction)
                
                status = "🔴 FRAUD" if transaction['is_actual_fraud'] else "🟢 LEGIT"
                print(f"{status} | TXN: {transaction['transaction_id']} | Amount: ₹{transaction['amount']:.2f}")
                
                time.sleep(1.0 / rate_per_second)
        except KeyboardInterrupt:
            print("\n⏹️  Stopping producer...")
            self.producer.close()

if __name__ == "__main__":
    producer = TransactionProducer()
    producer.start_streaming(rate_per_second=5)
