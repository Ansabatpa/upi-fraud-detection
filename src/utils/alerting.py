import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from twilio.rest import Client
import os
from datetime import datetime

class AlertingSystem:
    def __init__(self):
        # Email configuration
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.email_username = os.getenv('EMAIL_USERNAME', '')
        self.email_password = os.getenv('EMAIL_PASSWORD', '')
        self.from_email = os.getenv('FROM_EMAIL', 'alerts@frauddetector.com')
        
        # SMS configuration (Twilio)
        self.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID', '')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN', '')
        self.twilio_phone = os.getenv('TWILIO_PHONE', '')
        
        # Alert thresholds
        self.high_risk_threshold = 0.8
        self.critical_amount = 100000
    
    def send_email_alert(self, to_email, subject, body):
        """Send email alert"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'html'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_username, self.email_password)
                server.send_message(msg)
            
            print(f"✅ Email alert sent to {to_email}")
            return True
        except Exception as e:
            print(f"❌ Email error: {e}")
            return False
    
    def send_sms_alert(self, to_phone, message):
        """Send SMS alert via Twilio"""
        try:
            client = Client(self.twilio_account_sid, self.twilio_auth_token)
            
            message = client.messages.create(
                body=message,
                from_=self.twilio_phone,
                to=to_phone
            )
            
            print(f"✅ SMS alert sent to {to_phone}")
            return True
        except Exception as e:
            print(f"❌ SMS error: {e}")
            return False
    
    def trigger_fraud_alert(self, transaction_data, prediction_result):
        """Trigger fraud alert based on transaction"""
        is_fraud = prediction_result['is_fraud']
        probability = prediction_result['fraud_probability']
        amount = transaction_data.get('amount', 0)
        
        if is_fraud and (probability >= self.high_risk_threshold or amount >= self.critical_amount):
            # High-priority alert
            subject = f"🚨 CRITICAL FRAUD ALERT - ₹{amount:,.2f}"
            
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #f44336;">🚨 Critical Fraud Alert</h2>
                
                <div style="background: #ffebee; padding: 20px; border-radius: 10px; margin: 20px 0;">
                    <h3>Transaction Details:</h3>
                    <ul>
                        <li><strong>Amount:</strong> ₹{amount:,.2f}</li>
                        <li><strong>Fraud Probability:</strong> {probability*100:.1f}%</li>
                        <li><strong>Risk Level:</strong> {prediction_result['risk_level']}</li>
                        <li><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                        <li><strong>Transaction ID:</strong> {transaction_data.get('transaction_id', 'N/A')}</li>
                    </ul>
                </div>
                
                <h3>Recommended Action:</h3>
                <p style="color: #d32f2f; font-weight: bold;">{prediction_result['recommendation']}</p>
                
                <p style="margin-top: 30px; color: #666;">
                    This is an automated alert from UPI Fraud Detection System.
                </p>
            </body>
            </html>
            """
            
            # Send email to security team
            self.send_email_alert('security@company.com', subject, body)
            
            # Send SMS for critical alerts
            if amount >= self.critical_amount:
                sms_message = f"FRAUD ALERT: ₹{amount:,.2f} transaction detected with {probability*100:.0f}% fraud probability. IMMEDIATE ACTION REQUIRED."
                self.send_sms_alert('+1234567890', sms_message)
            
            return True
        
        return False
    
    def send_daily_report(self, stats):
        """Send daily fraud detection report"""
        subject = f"📊 Daily Fraud Detection Report - {datetime.now().strftime('%Y-%m-%d')}"
        
        body = f"""
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2 style="color: #667eea;">📊 Daily Fraud Detection Report</h2>
            
            <div style="background: #f8f9fa; padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h3>Statistics:</h3>
                <ul>
                    <li><strong>Total Transactions:</strong> {stats['total']:,}</li>
                    <li><strong>Fraud Detected:</strong> {stats['fraud']:,}</li>
                    <li><strong>Fraud Rate:</strong> {stats['fraud_rate']:.2%}</li>
                    <li><strong>Safe Transactions:</strong> {stats['safe']:,}</li>
                    <li><strong>Amount Blocked:</strong> ₹{stats.get('amount_blocked', 0):,.2f}</li>
                </ul>
            </div>
            
            <p style="margin-top: 30px; color: #666;">
                Generated by UPI Fraud Detection System
            </p>
        </body>
        </html>
        """
        
        self.send_email_alert('admin@company.com', subject, body)
