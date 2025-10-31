from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'fraud_detection_secret'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store transactions (in production, use a database)
transactions = []
stats = {
    'total': 0,
    'fraud': 0,
    'safe': 0
}

@app.route('/')
def index():
    return render_template('clean_dashboard.html')

@app.route('/api/check_transaction', methods=['POST'])
def check_transaction():
    """Receive and check a transaction"""
    try:
        import requests
        
        # Get transaction data from request
        data = request.get_json()
        
        # Send to ML model API
        response = requests.post('http://localhost:8000/predict', json=data)
        result = response.json()
        
        # Store transaction
        txn = {
            'id': f'TXN{len(transactions) + 1:05d}',
            'amount': data['amount'],
            'time': datetime.now().strftime('%H:%M:%S'),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'is_fraud': result['is_fraud'],
            'probability': result['fraud_probability'],
            'risk_level': result['risk_level'],
            'recommendation': result['recommendation']
        }
        
        transactions.insert(0, txn)
        if len(transactions) > 100:
            transactions.pop()
        
        # Update stats
        stats['total'] += 1
        if result['is_fraud']:
            stats['fraud'] += 1
        else:
            stats['safe'] += 1
        
        # Broadcast to all connected clients
        socketio.emit('new_transaction', {
            'transaction': txn,
            'stats': stats
        })
        
        return jsonify({'success': True, 'result': result})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/transactions')
def get_transactions():
    """Get recent transactions"""
    return jsonify(transactions[:50])

@app.route('/api/stats')
def get_stats():
    """Get statistics"""
    return jsonify(stats)

if __name__ == '__main__':
    print("="*70)
    print("🔒 CLEAN FRAUD DETECTION DASHBOARD - NO DEMO DATA")
    print("="*70)
    print("📍 Dashboard: http://localhost:5000")
    print("📍 Only shows transactions YOU submit!")
    print("="*70)
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
