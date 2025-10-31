from prometheus_client import Counter, Histogram, Gauge, generate_latest
import time
import logging
from functools import wraps

# Prometheus Metrics
fraud_predictions_total = Counter(
    'fraud_predictions_total',
    'Total number of fraud predictions',
    ['prediction_type']
)

prediction_latency = Histogram(
    'prediction_latency_seconds',
    'Time spent processing prediction',
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0]
)

model_accuracy = Gauge(
    'model_accuracy',
    'Current model accuracy'
)

active_alerts = Gauge(
    'active_fraud_alerts',
    'Number of active fraud alerts'
)

transaction_amount = Histogram(
    'transaction_amount_rupees',
    'Distribution of transaction amounts',
    buckets=[100, 500, 1000, 5000, 10000, 50000, 100000, 500000]
)

# Logger Setup
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/fraud_detection.log'),
        logging.StreamHandler()
    ]
)

class FraudDetectionMonitor:
    def __init__(self):
        self.start_time = time.time()
        self.total_predictions = 0
        self.fraud_detected = 0
        self.false_positives = 0
        self.true_positives = 0
        
    def record_prediction(self, is_fraud, probability, actual_fraud=None):
        """Record a fraud prediction"""
        self.total_predictions += 1
        
        if is_fraud:
            self.fraud_detected += 1
            fraud_predictions_total.labels(prediction_type='fraud').inc()
        else:
            fraud_predictions_total.labels(prediction_type='legitimate').inc()
        
        # If ground truth is available, track accuracy
        if actual_fraud is not None:
            if is_fraud and actual_fraud:
                self.true_positives += 1
            elif is_fraud and not actual_fraud:
                self.false_positives += 1
        
        logger.info(f"Prediction recorded: fraud={is_fraud}, probability={probability:.4f}")
        
    def get_metrics(self):
        """Get current metrics"""
        uptime = time.time() - self.start_time
        fraud_rate = self.fraud_detected / self.total_predictions if self.total_predictions > 0 else 0
        
        return {
            'total_predictions': self.total_predictions,
            'fraud_detected': self.fraud_detected,
            'fraud_rate': fraud_rate,
            'uptime_seconds': uptime,
            'true_positives': self.true_positives,
            'false_positives': self.false_positives
        }
    
    def log_transaction(self, transaction_data, prediction_result):
        """Log transaction details"""
        logger.info(f"Transaction processed: {transaction_data.get('transaction_id', 'N/A')}")
        logger.info(f"Prediction: {prediction_result}")

def monitor_latency(func):
    """Decorator to monitor function latency"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        latency = time.time() - start_time
        
        prediction_latency.observe(latency)
        logger.debug(f"{func.__name__} latency: {latency:.4f}s")
        
        return result
    return wrapper

def get_prometheus_metrics():
    """Get Prometheus metrics in text format"""
    return generate_latest()

# Global monitor instance
monitor = FraudDetectionMonitor()
