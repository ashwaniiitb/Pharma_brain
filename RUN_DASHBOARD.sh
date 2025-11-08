#!/bin/bash

# PHARMA-BRAIN Dashboard Launch Script

echo "🧠 Starting PHARMA-BRAIN Dashboard..."
echo "=================================="

# Activate environment
cd /Users/ashwanidubey/Desktop/repo/birr_quant_research
source venv/bin/activate

# Launch Streamlit
streamlit run brain_alpha/dashboard.py \
    --server.headless true \
    --server.port 8505 \
    --server.address localhost \
    --browser.gatherUsageStats false

echo ""
echo "Dashboard running at: http://localhost:8505"
echo "Press Ctrl+C to stop"

