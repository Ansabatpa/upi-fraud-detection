#!/bin/bash

echo "🚀 Starting Advanced UPI Fraud Detection System"
echo "================================================"

# Step 1: Generate advanced dataset
echo "📊 Step 1: Generating advanced dataset..."
python src/data_generation.py

# Step 2: Train ensemble model
echo "🤖 Step 2: Training ensemble model..."
python src/model_training.py

# Step 3: Generate explainability
echo "🔍 Step 3: Generating model explanations..."
python src/model_explainability.py

# Step 4: Start Kafka (in background)
echo "🔄 Step 4: Starting Kafka..."
docker-compose -f docker/docker-compose.yml up -d zookeeper kafka

# Wait for Kafka
sleep 10

# Step 5: Start API
echo "🌐 Step 5: Starting FastAPI backend..."
python src/api/main.py &

# Step 6: Start transaction producer
echo "📤 Step 6: Starting transaction producer..."
python src/streaming/kafka_producer.py &

# Step 7: Start fraud detector
echo "🕵️ Step 7: Starting real-time fraud detector..."
python src/streaming/fraud_detector.py &

# Step 8: Open dashboard
echo "🖥️  Step 8: Opening dashboard..."
echo "Dashboard: http://localhost:5000"
echo "API: http://localhost:8000/docs"

echo "✅ System started successfully!"
echo "Press Ctrl+C to stop all services"

wait
