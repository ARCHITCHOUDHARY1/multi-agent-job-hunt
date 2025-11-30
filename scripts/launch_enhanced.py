"""
Launch Script - Start Enhanced Multi-Agent Job Hunt System

This script starts both:
1. FastAPI Backend (port 8000)
2. Enhanced Gradio Frontend (port 7860)

Usage:
    python launch_enhanced.py
"""
import subprocess
import sys
import time
import requests
from pathlib import Path
import os

def print_banner():
    """Print startup banner."""
    print("\n" + "="*80)
    print("🚀 MULTI-AGENT JOB HUNT SYSTEM - ENHANCED LAUNCHER")
    print("="*80 + "\n")

def check_port(port):
    """Check if a port is available."""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result != 0  # True if port is available

def start_backend():
    """Start FastAPI backend."""
    print("📡 Starting FastAPI Backend...")
    print("   Port: 8000")
    print("   Docs: http://localhost:8000/docs\n")
    
    if not check_port(8000):
        print("⚠️  Port 8000 is already in use!")
        print("   Backend might already be running\n")
        return None
    
    # Start uvicorn
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    # Wait for backend to start
    print("⏳ Waiting for backend to start...")
    for i in range(30):
        try:
            response = requests.get("http://localhost:8000/health", timeout=1)
            if response.status_code == 200:
                print("✅ Backend is running!\n")
                return backend_process
        except:
            time.sleep(1)
            print(".", end="", flush=True)
    
    print("\n❌ Backend failed to start\n")
    return None

def start_frontend():
    """Start Enhanced Gradio frontend."""
    print("\n🎨 Starting Enhanced Gradio Frontend...")
    print("   Port: 7860")
    print("   UI: http://localhost:7860\n")
    
    if not check_port(7860):
        print("⚠️  Port 7860 is already in use!")
        print("   Frontend might already be running\n")
        return None
    
    # Start Gradio with enhanced frontend
    frontend_process = subprocess.Popen(
        [sys.executable, "src/frontend_enhanced.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )
    
    print("⏳ Waiting for frontend to start...")
    time.sleep(3)
    print("✅ Frontend is starting...\n")
    
    return frontend_process

def main():
    """Main launcher function."""
    print_banner()
    
    # Check dependencies
    print("🔍 Checking dependencies...\n")
    
    try:
        import fastapi
        import uvicorn
        import gradio
        print("✅ All dependencies installed\n")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("\nInstall with:")
        print("   uv pip install fastapi uvicorn gradio python-multipart\n")
        return
    
    print("="*80)
    print("🌐 STARTING ENHANCED SYSTEM WITH NEW FEATURES")
    print("="*80 + "\n")
    print("✨ New Features:")
    print("   • Resume upload capability")
    print("   • Data management (export/clear)")
    print("   • Chrome extension link")
    print("   • Cleaner, simplified UI\n")
    
    # Start backend
    backend = start_backend()
    
    if not backend:
        print("❌ Failed to start backend. Exiting.\n")
        return
    
    # Start frontend
    frontend = start_frontend()
    
    if not frontend:
        print("⚠️  Frontend failed to start, but backend is running\n")
    
    # Print access info
    print("="*80)
    print("✅ ENHANCED SYSTEM IS RUNNING")
    print("="*80 + "\n")
    
    print("🌐 Access Points:\n")
    print("   🎨 Gradio UI:        http://localhost:7860")
    print("   📡 API Backend:      http://localhost:8000")
    print("   📚 API Docs:         http://localhost:8000/docs")
    print("   📖 API ReDoc:        http://localhost:8000/redoc")
    
    print("\n💡 Enhanced Features:\n")
    print("   ✅ Resume Upload & Processing")
    print("   ✅ Job Matching Dashboard")
    print("   ✅ Learning Roadmap Generator")
    print("   ✅ AI Chat Assistant")
    print("   ✅ Data Management (Export/Clear)")
    print("   ✅ Chrome Extension Link")
    print("   ✅ REST API Access")
    
    print("\n⌨️  Press Ctrl+C to stop all servers\n")
    
    # Keep running
    try:
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if backend and backend.poll() is not None:
                print("\n❌ Backend stopped unexpectedly")
                break
            
            if frontend and frontend.poll() is not None:
                print("\n❌ Frontend stopped unexpectedly")
                break
            
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down servers...")
        
        if backend:
            backend.terminate()
            backend.wait(timeout=5)
            print("✅ Backend stopped")
        
        if frontend:
            frontend.terminate()
            frontend.wait(timeout=5)
            print("✅ Frontend stopped")
        
        print("\n👋 System stopped. Goodbye!\n")

if __name__ == "__main__":
    if "--help" in sys.argv or "-h" in sys.argv:
        print("\nEnhanced Multi-Agent Job Hunt System Launcher")
        print("\nUsage: python launch_enhanced.py")
        print("\nThis starts both:")
        print("  - FastAPI backend (port 8000)")
        print("  - Enhanced Gradio frontend (port 7860)")
        print("\nNew Features:")
        print("  - Resume upload capability")
        print("  - Data management (export & clear)")
        print("  - Chrome extension download link")
        print("\nPress Ctrl+C to stop all servers\n")
        sys.exit(0)
    
    main()
