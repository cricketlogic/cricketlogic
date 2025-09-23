#!/bin/bash

echo "🏏 Starting CricketLogic UI Development Environment"
echo "=============================================="

# Check if dependencies are installed
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

echo "🚀 Starting development server..."
echo "   Frontend: http://localhost:5173"
echo "   API Backend: http://localhost:8000 (make sure cricketlogic backend is running)"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

npm run dev