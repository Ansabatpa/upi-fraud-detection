from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import requests
import random
import time
from datetime import datetime
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = 'fraud_detection_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store recent transactions in memory
recent_transactions = []
stats = {
    'total': 0,
    'fraud': 0,
    'safe': 0
}

@app.route('/')
def index():
    return render_template('realtime_dashboard.html')

@app.route('/api/stats')
def get_stats():
    return jsonify(stats)

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connection_response', {'data': 'Connected to real-time stream'})

def generate_transactions():
    """Background thread to generate and check transactions"""
    while True:
        # Generate realistic transaction
        hour = datetime.now().hour
        is_night = 1 if hour >= 22 or hour <= 6 else 0
        
        # Simulate fraud (10% chance)
        is_fraud_sim = random.random() < 0.1
        
        if is_fraud_sim:
            amount = random.uniform(50000, 150000)
            transaction_type = random.choice([1, 2])
        else:
            amount = random.uniform(1000, 20000)
            transaction_type = random.choice([0, 1, 3, 4])
        
        transaction = {
            'amount': round(amount, 2),
            'hour': hour,
            'day_of_week': datetime.now().weekday(),
            'is_weekend': 1 if datetime.now().weekday() >= 5 else 0,
            'is_night': is_night,
            'user_avg_amount': 10000,
            'user_std_amount': 5000,
            'user_txn_count': 100,
            'amount_deviation': abs(amount - 10000) / 5000,
            'transaction_type_encoded': transaction_type,
            'channel_encoded': random.choice([0, 1, 2, 3]),
            'location_lat': 28.6139,
            'location_lon': 77.2090
        }
        
        try:
            # Check with API
            response = requests.post('http://localhost:8000/predict', json=transaction, timeout=5)
            result = response.json()
            
            # Prepare transaction data
            txn_data = {
                'id': f'TXN{int(time.time() * 1000)}',
                'amount': transaction['amount'],
                'time': datetime.now().strftime('%H:%M:%S'),
                'is_fraud': result['is_fraud'],
                'probability': result['fraud_probability'],
                'risk_level': result['risk_level']
            }
            
            # Update stats
            stats['total'] += 1
            if result['is_fraud']:
                stats['fraud'] += 1
            else:
                stats['safe'] += 1
            
            # Add to recent transactions
            recent_transactions.insert(0, txn_data)
            if len(recent_transactions) > 50:
                recent_transactions.pop()
            
            # Emit to all connected clients
            socketio.emit('new_transaction', {
                'transaction': txn_data,
                'stats': stats
            })
            
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(2)  # 1 transaction every 2 seconds

# Start background thread
thread = threading.Thread(target=generate_transactions, daemon=True)
thread.start()

if __name__ == '__main__':
    print("="*70)
    print("🔴 REAL-TIME FRAUD DETECTION DASHBOARD")
    print("="*70)
    print("📍 Dashboard: http://localhost:5001")
    print("⚡ Live transactions streaming...")
    print("="*70)
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
