import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

class AdvancedDataGenerator:
    def __init__(self, n_samples=1000000, fraud_rate=0.02):
        self.n_samples = n_samples
        self.fraud_rate = fraud_rate
        np.random.seed(42)
        
    def generate_advanced_dataset(self):
        """Generate dataset with realistic fraud patterns"""
        print(f"🔧 Generating {self.n_samples:,} transactions with advanced features...")
        
        batch_size = 100000
        all_data = []
        
        for batch_idx in range(0, self.n_samples, batch_size):
            current_batch_size = min(batch_size, self.n_samples - batch_idx)
            batch_data = self._generate_batch(current_batch_size)
            all_data.append(batch_data)
            print(f"  ✓ Batch {batch_idx//batch_size + 1}/{(self.n_samples + batch_size - 1)//batch_size}")
        
        df = pd.concat(all_data, ignore_index=True)
        return self._add_advanced_features(df)
    
    def _generate_batch(self, size):
        """Generate a single batch of data"""
        # Base transaction data
        data = {
            'transaction_id': [f'TXN{i:010d}' for i in range(size)],
            'user_id': np.random.randint(1000, 50000, size),
            'merchant_id': np.random.randint(100, 5000, size),
            'amount': np.random.lognormal(7, 2, size),
            'timestamp': [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(size)],
            'device_id': [f'DEV{np.random.randint(1000, 99999)}' for _ in range(size)],
            'location_lat': np.random.uniform(8.4, 35.5, size),
            'location_lon': np.random.uniform(68.7, 97.4, size),
            'transaction_type': np.random.choice(['PAYMENT', 'TRANSFER', 'CASH_OUT', 'DEBIT', 'CASH_IN'], size),
            'channel': np.random.choice(['mobile_app', 'web', 'pos', 'atm'], size, p=[0.6, 0.2, 0.15, 0.05]),
            'is_fraud': np.random.choice([0, 1], size, p=[1-self.fraud_rate, self.fraud_rate])
        }
        
        df = pd.DataFrame(data)
        
        # Add fraud patterns
        fraud_mask = df['is_fraud'] == 1
        
        # Fraud characteristics
        df.loc[fraud_mask, 'amount'] = np.random.uniform(50000, 200000, fraud_mask.sum())
        df.loc[fraud_mask, 'transaction_type'] = np.random.choice(['TRANSFER', 'CASH_OUT'], fraud_mask.sum())
        df.loc[fraud_mask, 'channel'] = 'mobile_app'
        
        return df
    
    def _add_advanced_features(self, df):
        """Add temporal and behavioral features"""
        print("🔧 Engineering advanced features...")
        
        # Temporal features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['is_night'] = ((df['hour'] >= 22) | (df['hour'] <= 6)).astype(int)
        
        # User behavioral features
        user_stats = df.groupby('user_id').agg({
            'amount': ['mean', 'std', 'count'],
            'transaction_id': 'count'
        }).reset_index()
        user_stats.columns = ['user_id', 'user_avg_amount', 'user_std_amount', 'user_txn_count', 'user_total_txns']
        df = df.merge(user_stats, on='user_id', how='left')
        
        # Amount deviation from user average
        df['amount_deviation'] = np.abs(df['amount'] - df['user_avg_amount']) / (df['user_std_amount'] + 1)
        
        # Encode categorical variables
        df['transaction_type_encoded'] = pd.Categorical(df['transaction_type']).codes
        df['channel_encoded'] = pd.Categorical(df['channel']).codes
        
        print("✅ Feature engineering complete!")
        return df
    
    def save_dataset(self, df, filepath='data/upi_transactions_advanced.csv'):
        """Save generated dataset"""
        # Get the directory of the current script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up one level to project root
        project_root = os.path.dirname(script_dir)
        # Create full path
        full_path = os.path.join(project_root, filepath)
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        
        # Save the file
        df.to_csv(full_path, index=False)
        print(f"\n✅ Dataset saved to: {full_path}")
        print(f"📊 Total transactions: {len(df):,}")
        print(f"📊 Fraud rate: {df['is_fraud'].mean()*100:.2f}%")
        print(f"📊 Features: {len(df.columns)}")

if __name__ == "__main__":
    generator = AdvancedDataGenerator(n_samples=1000000, fraud_rate=0.02)
    df = generator.generate_advanced_dataset()
    generator.save_dataset(df)
