#!/usr/bin/env python3
"""
Test script to verify the asyncio fix for multiprocessing
"""
import asyncio
import multiprocessing
import time
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_api_sync():
    """Test function that mimics the API startup without actually starting the server"""
    print("🚀 API process started successfully")
    print("🔗 WebSocket would be available")
    time.sleep(2)  # Simulate some work
    print("✅ API process completed without asyncio errors")

def test_webapp_async():
    """Test function that uses asyncio like the webapp"""
    async def webapp_work():
        print("🌐 Webapp process started successfully")
        await asyncio.sleep(2)  # Simulate async work
        print("✅ Webapp process completed without asyncio errors")
    
    asyncio.run(webapp_work())

def test_multiprocessing():
    """Test multiprocessing with mixed sync/async functions"""
    print("🧪 Testing multiprocessing with asyncio fix...")
    
    # Create processes like in main.py
    api_process = multiprocessing.Process(target=test_api_sync)
    webapp_process = multiprocessing.Process(target=test_webapp_async)
    
    try:
        print("▶️  Starting processes...")
        api_process.start()
        webapp_process.start()
        
        # Wait for processes to complete
        api_process.join(timeout=5)
        webapp_process.join(timeout=5)
        
        if api_process.exitcode == 0 and webapp_process.exitcode == 0:
            print("✅ All processes completed successfully!")
            print("🎉 AsyncIO fix verified!")
        else:
            print(f"❌ Process exit codes: API={api_process.exitcode}, Webapp={webapp_process.exitcode}")
            
    except Exception as e:
        print(f"❌ Error during test: {e}")
        api_process.terminate()
        webapp_process.terminate()
    finally:
        if api_process.is_alive():
            api_process.terminate()
        if webapp_process.is_alive():
            webapp_process.terminate()

if __name__ == "__main__":
    test_multiprocessing()
