import subprocess
import sys
import time
import os
import signal

def print_banner():
    """Print startup banner."""
    print("\n" + "="*80)
    print("MULTI-AGENT JOB HUNT SYSTEM - UNIFIED LAUNCHER")
    print("="*80 + "\n")

def start_backend():
    """Start FastAPI backend."""
    print("Starting FastAPI Backend...")
    print("   Port: 8000")
    print("   Docs: http://localhost:8000/docs\n")
    
    # Start uvicorn
    # We use sys.executable to ensure we use the same python interpreter
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
        cwd=os.getcwd(),
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    return backend_process

def start_frontend():
    """Start Gradio frontend."""
    print("\nStarting Gradio Frontend...")
    print("   Port: 7860")
    print("   UI: http://localhost:7860\n")
    
    # Start Gradio
    frontend_process = subprocess.Popen(
        [sys.executable, "frontend/main_premium.py"],
        cwd=os.getcwd(),
        stdout=sys.stdout,
        stderr=sys.stderr
    )
    return frontend_process

def main():
    """Main launcher function."""
    print_banner()
    
    # Add the current directory to PYTHONPATH so modules can be found
    os.environ["PYTHONPATH"] = os.getcwd()
    
    backend = None
    frontend = None

    try:
        # Start backend
        backend = start_backend()
        
        # Give backend a moment to initialize
        time.sleep(2)
        
        # Start frontend
        frontend = start_frontend()
        
        print("\nSYSTEM IS RUNNING")
        print("   Press Ctrl+C to stop all servers\n")
        
        # Keep the script running to monitor processes
        while True:
            time.sleep(1)
            if backend.poll() is not None:
                print("\nBackend stopped unexpectedly")
                break
            if frontend.poll() is not None:
                print("\nFrontend stopped unexpectedly")
                break

    except KeyboardInterrupt:
        print("\n\nShutting down servers...")
    finally:
        if backend:
            backend.terminate()
            print("Backend stopped")
        if frontend:
            frontend.terminate()
            print("Frontend stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
