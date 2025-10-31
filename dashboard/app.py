from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__)

# Get project root
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)

# FastAPI backend URL
API_URL = "http://localhost:8000"

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/analytics')
def analytics():
    """Analytics page"""
    return render_template('analytics.html')

@app.route('/explainability')
def explainability():
    """Explainability page"""
    return render_template('explainability.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    """Proxy to FastAPI backend"""
    try:
        data = request.get_json()
        response = requests.post(f"{API_URL}/predict", json=data)
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def stats():
    """Get model stats"""
    try:
        response = requests.get(f"{API_URL}/stats")
        return jsonify(response.json())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    try:
        response = requests.get(f"{API_URL}/health")
        return jsonify(response.json())
    except:
        return jsonify({'status': 'API not reachable'}), 503

if __name__ == '__main__':
    print("="*60)
    print("🌐 Starting UPI Fraud Detection Dashboard")
    print("="*60)
    print()
    print("📍 Dashboard: http://localhost:5000")
    print("📍 Analytics: http://localhost:5000/analytics")
    print("📍 Explainability: http://localhost:5000/explainability")
    print()
    print("⚠️  Make sure FastAPI is running on port 8000")
    print("   Run: python src/api/main.py")
    print()
    print("Press CTRL+C to stop the server")
    print("="*60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
