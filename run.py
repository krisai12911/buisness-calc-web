#!/usr/bin/env python3
"""
SK Bill Backend Server
Run this file to start the FastAPI server
"""

import uvicorn
from seed_data import create_initial_data

if __name__ == "__main__":
    # Create initial data
    print("🌱 Creating initial data...")
    create_initial_data()
    
    # Start the server
    print("🚀 Starting SK Bill API server...")
    print("📋 API Documentation: http://localhost:8000/docs")
    print("🔗 API Base URL: http://localhost:8000")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
