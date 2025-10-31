// Dashboard State
let state = {
    totalTransactions: 0,
    fraudCount: 0,
    legitimateCount: 0,
    fraudRate: 0,
    alerts: [],
    fraudTrendData: [],
    riskDistribution: { low: 0, medium: 0, high: 0 }
};

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Initializing Advanced Fraud Detection Dashboard');
    initializeCharts();
    startRealTimeUpdates();
    fetchInitialData();
});

// Fetch Initial Data
async function fetchInitialData() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        updateDashboard(data);
    } catch (error) {
        console.error('Error fetching initial data:', error);
    }
}

// Start Real-Time Updates
function startRealTimeUpdates() {
    // Simulate real-time updates every 2 seconds
    setInterval(async () => {
        try {
            const response = await fetch('/api/latest-transactions');
            const transactions = await response.json();
            
            transactions.forEach(transaction => {
                processTransaction(transaction);
            });
        } catch (error) {
            console.error('Error fetching real-time data:', error);
        }
    }, 2000);
}

// Process New Transaction
function processTransaction(transaction) {
    state.totalTransactions++;
    
    const isFraud = transaction.fraud_prediction === 1;
    
    if (isFraud) {
        state.fraudCount++;
    } else {
        state.legitimateCount++;
    }
    
    // Update fraud rate
    state.fraudRate = (state.fraudCount / state.totalTransactions * 100).toFixed(2);
    
    // Update risk distribution
    if (transaction.risk_level === 'HIGH') {
        state.riskDistribution.high++;
    } else if (transaction.risk_level === 'MEDIUM') {
        state.riskDistribution.medium++;
    } else {
        state.riskDistribution.low++;
    }
    
    // Add to alerts
    addAlert(transaction);
    
    // Update UI
    updateMetrics();
    updateCharts();
}

// Update Metrics
function updateMetrics() {
    document.getElementById('total-txns').textContent = state.totalTransactions.toLocaleString();
    document.getElementById('fraud-count').textContent = state.fraudCount.toLocaleString();
    document.getElementById('legit-count').textContent = state.legitimateCount.toLocaleString();
    document.getElementById('fraud-rate').textContent = state.fraudRate + '%';
}

// Add Alert to UI
function addAlert(transaction) {
    const isFraud = transaction.fraud_prediction === 1;
    const alertClass = isFraud ? 'fraud' : 'legitimate';
    const icon = isFraud ? '🚨' : '✅';
    const riskClass = transaction.risk_level.toLowerCase();
    
    const alertHtml = `
        <div class="alert-box ${alertClass}">
            <div class="alert-header">
                <span class="alert-id">${icon} ${transaction.transaction_id}</span>
                <span class="alert-time">${new Date().toLocaleTimeString()}</span>
            </div>
            <div class="alert-details">
                <div class="alert-detail">
                    <strong>Amount:</strong> ₹${transaction.amount.toFixed(2)}
                </div>
                <div class="alert-detail">
                    <strong>Probability:</strong> ${(transaction.fraud_probability * 100).toFixed(2)}%
                </div>
                <div class="alert-detail">
                    <strong>Risk:</strong> <span class="risk-badge ${riskClass}">${transaction.risk_level}</span>
                </div>
                <div class="alert-detail">
                    <strong>Type:</strong> ${transaction.transaction_type || 'N/A'}
                </div>
            </div>
        </div>
    `;
    
    const alertsContainer = document.getElementById('alerts-container');
    alertsContainer.insertAdjacentHTML('afterbegin', alertHtml);
    
    // Keep only last 50 alerts
    const alerts = alertsContainer.children;
    if (alerts.length > 50) {
        alertsContainer.removeChild(alerts[alerts.length - 1]);
    }
}

// Initialize Charts
function initializeCharts() {
    // Fraud Trend Chart
    const fraudTrendData = [{
        x: Array.from({length: 24}, (_, i) => i + ':00'),
        y: Array.from({length: 24}, () => Math.floor(Math.random() * 50)),
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Fraud Incidents',
        line: { color: '#f44336', width: 3 },
        marker: { size: 8 }
    }];
    
    const fraudTrendLayout = {
        title: 'Fraud Trend (Last 24 Hours)',
        xaxis: { title: 'Hour' },
        yaxis: { title: 'Incidents' },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { family: 'Segoe UI' }
    };
    
    Plotly.newPlot('fraud-trend-chart', fraudTrendData, fraudTrendLayout, {responsive: true});
    
    // Risk Distribution Chart
    const riskDistData = [{
        values: [70, 20, 10],
        labels: ['Low Risk', 'Medium Risk', 'High Risk'],
        type: 'pie',
        marker: {
            colors: ['#4caf50', '#ff9800', '#f44336']
        },
        textinfo: 'label+percent',
        textposition: 'outside',
        hole: 0.4
    }];
    
    const riskDistLayout = {
        title: 'Risk Distribution',
        paper_bgcolor: 'rgba(0,0,0,0)',
        font: { family: 'Segoe UI' }
    };
    
    Plotly.newPlot('risk-distribution-chart', riskDistData, riskDistLayout, {responsive: true});
    
    // Transaction Volume Chart
    const volumeData = [{
        x: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        y: [1200, 1900, 1500, 2100, 2400, 1800, 1300],
        type: 'bar',
        marker: {
            color: '#667eea',
            line: {
                color: '#764ba2',
                width: 2
            }
        }
    }];
    
    const volumeLayout = {
        title: 'Weekly Transaction Volume',
        xaxis: { title: 'Day' },
        yaxis: { title: 'Transactions' },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { family: 'Segoe UI' }
    };
    
    Plotly.newPlot('volume-chart', volumeData, volumeLayout, {responsive: true});
    
    // Model Performance Chart
    const performanceData = [{
        x: ['Precision', 'Recall', 'F1-Score', 'Accuracy'],
        y: [0.987, 0.962, 0.974, 0.983],
        type: 'bar',
        marker: {
            color: ['#4caf50', '#2196F3', '#ff9800', '#9c27b0']
        }
    }];
    
    const performanceLayout = {
        title: 'Model Performance Metrics',
        yaxis: { title: 'Score', range: [0, 1] },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(0,0,0,0)',
        font: { family: 'Segoe UI' }
    };
    
    Plotly.newPlot('performance-chart', performanceData, performanceLayout, {responsive: true});
}

// Update Charts with New Data
function updateCharts() {
    // Update Risk Distribution
    const riskValues = [
        state.riskDistribution.low,
        state.riskDistribution.medium,
        state.riskDistribution.high
    ];
    
    Plotly.restyle('risk-distribution-chart', {
        values: [riskValues]
    });
}

// Simulate Real-Time Data (for demo purposes)
function simulateTransaction() {
    const isFraud = Math.random() < 0.05;
    const probability = isFraud ? Math.random() * 0.5 + 0.5 : Math.random() * 0.3;
    
    const transaction = {
        transaction_id: 'TXN' + Math.floor(Math.random() * 1000000000),
        amount: isFraud ? Math.random() * 100000 + 50000 : Math.random() * 20000 + 1000,
        fraud_prediction: isFraud ? 1 : 0,
        fraud_probability: probability,
        risk_level: probability > 0.8 ? 'HIGH' : probability > 0.5 ? 'MEDIUM' : 'LOW',
        transaction_type: ['PAYMENT', 'TRANSFER', 'CASH_OUT'][Math.floor(Math.random() * 3)]
    };
    
    processTransaction(transaction);
}

// Start simulation
setInterval(simulateTransaction, 3000);

// Export functions for use in other scripts
window.dashboardAPI = {
    processTransaction,
    updateMetrics,
    updateCharts
};
