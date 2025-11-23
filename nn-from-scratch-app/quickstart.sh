#!/bin/bash

# Neural Networks Learning Platform - Quick Start Script
# This script sets up and runs the platform locally

set -e

echo "🧠 Neural Networks Learning Platform - Quick Start"
echo "=================================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.11+ first."
    exit 1
fi

echo "✅ Node.js version: $(node --version)"
echo "✅ Python version: $(python3 --version)"
echo ""

# Ask for setup method
echo "Choose setup method:"
echo "1) Docker (recommended - easiest)"
echo "2) Local development (manual setup)"
read -p "Enter choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    # Docker setup
    if ! command -v docker &> /dev/null; then
        echo "❌ Docker is not installed. Please install Docker first or choose option 2."
        exit 1
    fi

    echo ""
    echo "🐳 Starting with Docker..."
    echo ""

    docker-compose -f infra/docker-compose.yml up --build

elif [ "$choice" = "2" ]; then
    # Local setup
    echo ""
    echo "🔧 Setting up local development..."
    echo ""

    # Backend setup
    echo "📦 Setting up backend..."
    cd apps/api

    if [ ! -d "venv" ]; then
        echo "Creating Python virtual environment..."
        python3 -m venv venv
    fi

    echo "Activating virtual environment..."
    source venv/bin/activate

    echo "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt

    echo "✅ Backend setup complete"
    echo ""

    # Frontend setup
    cd ../web
    echo "📦 Setting up frontend..."

    if [ ! -d "node_modules" ]; then
        echo "Installing npm dependencies..."
        npm install
    fi

    echo "✅ Frontend setup complete"
    echo ""

    # Start services
    echo "🚀 Starting services..."
    echo ""
    echo "Starting backend on http://localhost:8000 ..."
    cd ../api
    source venv/bin/activate
    uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
    BACKEND_PID=$!

    echo "Waiting for backend to start..."
    sleep 5

    echo "Starting frontend on http://localhost:3000 ..."
    cd ../web
    npm run dev &
    FRONTEND_PID=$!

    echo ""
    echo "✅ Services started!"
    echo ""
    echo "🌐 Access the app at: http://localhost:3000"
    echo "📚 API docs at: http://localhost:8000/docs"
    echo ""
    echo "Press Ctrl+C to stop all services"

    # Wait for Ctrl+C
    trap "echo ''; echo 'Stopping services...'; kill $BACKEND_PID $FRONTEND_PID; exit" INT
    wait

else
    echo "Invalid choice. Please run again and select 1 or 2."
    exit 1
fi
