#!/bin/bash

# ML-Based Intelligent CAPTCHA - Quick Start Script
# This script sets up and runs the entire project

echo "========================================================"
echo "ML-Based Intelligent CAPTCHA - Quick Start"
echo "========================================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo -e "${RED}✗ Python 3 is not installed${NC}"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

echo -e "${GREEN}✓ Python 3 found${NC}"

# Step 1: Install dependencies
echo ""
echo "Step 1: Installing Python dependencies..."
cd backend
pip install -r requirements.txt > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Step 2: Generate training data
echo ""
echo "Step 2: Generating training dataset..."
cd ../ml_training

if [ ! -f "training_data.csv" ]; then
    python3 generate_dataset.py
    echo -e "${GREEN}✓ Training data generated${NC}"
else
    echo -e "${YELLOW}⚠ Training data already exists (skipping)${NC}"
fi

# Step 3: Train ML model
echo ""
echo "Step 3: Training ML model..."

if [ ! -f "../backend/ml_model.pkl" ]; then
    python3 train_model.py
    echo -e "${GREEN}✓ Model trained and saved${NC}"
else
    echo -e "${YELLOW}⚠ Model already exists (skipping training)${NC}"
fi

# Step 4: Start backend server
echo ""
echo "========================================================"
echo "Setup Complete! Starting servers..."
echo "========================================================"
echo ""

cd ../backend
echo -e "${GREEN}Starting Flask Backend on http://localhost:5000${NC}"
python3 app.py &
BACKEND_PID=$!

# Wait for backend to start
sleep 3

# Step 5: Start frontend server
cd ../frontend
echo -e "${GREEN}Starting Frontend Server on http://localhost:8000${NC}"
python3 -m http.server 8000 &
FRONTEND_PID=$!

# Wait for frontend to start
sleep 2

echo ""
echo "========================================================"
echo -e "${GREEN}✓ All servers are running!${NC}"
echo "========================================================"
echo ""
echo "Access the application at:"
echo -e "${GREEN}http://localhost:8000/index.html${NC}"
echo ""
echo "Backend API:"
echo -e "${GREEN}http://localhost:5000${NC}"
echo ""
echo "Press Ctrl+C to stop all servers"
echo ""

# Wait for user interrupt
trap "kill $BACKEND_PID $FRONTEND_PID; echo ''; echo 'Servers stopped.'; exit" INT

wait