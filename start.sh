#!/bin/bash

# AEO App - Quick Start Script
# This script helps you start both backend and frontend servers

set -e

echo "🚀 AEO App - Starting Application..."
echo ""

# Check if we're in the right directory
if [ ! -f "src/main.py" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found. Please create it from .env.example"
    exit 1
fi

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python
if ! command_exists python3; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi

# Check Node/npm
if ! command_exists npm; then
    echo "❌ Error: npm is not installed"
    exit 1
fi

echo "✅ Prerequisites check passed"
echo ""

# Setup Python backend
echo "📦 Setting up Python backend..."
if [ ! -d "venv" ]; then
    echo "   Creating virtual environment..."
    python3 -m venv venv
fi

echo "   Activating virtual environment..."
source venv/bin/activate

echo "   Installing Python dependencies..."
pip install -q -r requirements.txt

echo "✅ Backend setup complete"
echo ""

# Setup Frontend
echo "📦 Setting up Frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "   Installing frontend dependencies..."
    npm install
else
    echo "   Dependencies already installed"
fi

if [ ! -f ".env" ]; then
    echo "   Creating frontend .env file..."
    cp .env.example .env
fi

cd ..

echo "✅ Frontend setup complete"
echo ""

# Start servers
echo "🎯 Starting servers..."
echo ""
echo "   Backend will run on: http://localhost:8000"
echo "   Frontend will run on: http://localhost:5173"
echo ""
echo "⚠️  Keep this terminal open. Press Ctrl+C to stop all servers."
echo ""

# Start backend in background
echo "🔧 Starting backend server..."
source venv/bin/activate
python -m src.main &
BACKEND_PID=$!

# Wait for backend to start
sleep 5

# Start frontend
echo "🎨 Starting frontend server..."
cd frontend
npm run dev &
FRONTEND_PID=$!

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
