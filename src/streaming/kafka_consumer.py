from kafka import KafkaConsumer
import json
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FraudAlertConsumer:
    def __init__(self, bootstrap_servers='localhost:9092'):
        self.consumer = KafkaConsumer(
            'fraud-alerts',
            bootstrap_servers=bootstrap_servers,
            value_deserializer=lambda v: json.loads(v.decode('utf-8')),
            group_id='alert-monitoring-group',
            auto_offset_reset='latest'
        )
        
        logger.info("🚨 Fraud Alert Consumer initialized")
        
    def start_monitoring(self):
        """Start monitoring fraud alerts"""
        logger.info("👁️  Starting fraud alert monitoring...\n")
        
        try:
            for message in self.consumer:
                alert = message.value
                self.process_alert(alert)
        except KeyboardInterrupt:
            logger.info("\n⏹️  Stopping alert consumer...")
            self.consumer.close()
    
    def process_alert(self, alert):
        """Process and display fraud alert"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        logger.warning(f"""
        {'='*60}
        🚨 FRAUD ALERT DETECTED 🚨
        {'='*60}
        Time: {timestamp}
        Transaction ID: {alert.get('transaction_id')}
        Amount: ₹{alert.get('amount', 0):.2f}
        User ID: {alert.get('user_id')}
        Fraud Probability: {alert.get('fraud_probability', 0)*100:.2f}%
        Risk Level: {alert.get('risk_level')}
        Transaction Type: {alert.get('transaction_type')}
        Channel: {alert.get('channel')}
        {'='*60}
        """)
        
        # Here you can add logic to:
        # - Send email/SMS alerts
        # - Block user temporarily
        # - Create ticket in fraud investigation system
        # - Update dashboard in real-time

if __name__ == "__main__":
    consumer = FraudAlertConsumer()
    consumer.start_monitoring()
