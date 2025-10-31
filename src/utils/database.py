from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

# Database configuration
DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost:5432/fraud_db')

# For SQLite (local development)
# DATABASE_URL = 'sqlite:///fraud_detection.db'

Base = declarative_base()
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Transaction(Base):
    __tablename__ = 'transactions'
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, nullable=False, index=True)
    user_id = Column(String, index=True)
    amount = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    transaction_type = Column(String)
    channel = Column(String)
    
    # Location
    location_lat = Column(Float)
    location_lon = Column(Float)
    
    # ML Features
    hour = Column(Integer)
    day_of_week = Column(Integer)
    is_weekend = Column(Boolean)
    is_night = Column(Boolean)
    user_avg_amount = Column(Float)
    user_std_amount = Column(Float)
    user_txn_count = Column(Integer)
    amount_deviation = Column(Float)
    
    # Fraud Detection Results
    is_fraud = Column(Boolean)
    fraud_probability = Column(Float)
    risk_level = Column(String)
    model_version = Column(String, default='v2.0')
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    ip_address = Column(String)
    
class FraudAlert(Base):
    __tablename__ = 'fraud_alerts'
    
    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, nullable=False)
    alert_type = Column(String)  # HIGH, MEDIUM, LOW
    severity = Column(Integer)  # 1-10
    description = Column(Text)
    status = Column(String, default='OPEN')  # OPEN, INVESTIGATING, RESOLVED, FALSE_POSITIVE
    assigned_to = Column(String)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True)
    phone = Column(String)
    is_blocked = Column(Boolean, default=False)
    fraud_score = Column(Float, default=0.0)
    total_transactions = Column(Integer, default=0)
    fraud_count = Column(Integer, default=0)
    last_transaction = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(Integer, primary_key=True, index=True)
    action = Column(String)
    user_id = Column(String)
    transaction_id = Column(String)
    details = Column(Text)
    ip_address = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create tables
def init_db():
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully!")

# Database manager
class DatabaseManager:
    def __init__(self):
        self.db = SessionLocal()
    
    def save_transaction(self, transaction_data):
        """Save transaction to database"""
        try:
            txn = Transaction(**transaction_data)
            self.db.add(txn)
            self.db.commit()
            self.db.refresh(txn)
            return txn.id
        except Exception as e:
            self.db.rollback()
            raise e
    
    def save_alert(self, alert_data):
        """Save fraud alert"""
        try:
            alert = FraudAlert(**alert_data)
            self.db.add(alert)
            self.db.commit()
            return alert.id
        except Exception as e:
            self.db.rollback()
            raise e
    
    def get_user_history(self, user_id, limit=10):
        """Get user transaction history"""
        return self.db.query(Transaction)\
            .filter(Transaction.user_id == user_id)\
            .order_by(Transaction.timestamp.desc())\
            .limit(limit).all()
    
    def get_fraud_statistics(self, days=30):
        """Get fraud statistics"""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        
        total = self.db.query(Transaction).filter(Transaction.timestamp >= cutoff).count()
        fraud = self.db.query(Transaction).filter(
            Transaction.timestamp >= cutoff,
            Transaction.is_fraud == True
        ).count()
        
        return {
            'total_transactions': total,
            'fraud_count': fraud,
            'fraud_rate': fraud / total if total > 0 else 0,
            'period_days': days
        }
    
    def close(self):
        self.db.close()

if __name__ == "__main__":
    init_db()
