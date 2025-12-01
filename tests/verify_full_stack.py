import asyncio
import websockets
import json
import requests
import sys

async def verify_websocket():
    uri = "ws://localhost:8000/ws/stream"
    print(f"\n🔌 Connecting to WebSocket: {uri}")
    try:
        async with websockets.connect(uri) as websocket:
            # Wait for connection message
            response = await websocket.recv()
            data = json.loads(response)
            if data.get("type") == "connection" and data.get("status") == "connected":
                print("✅ WebSocket Connected Successfully")
                print(f"   Session ID: {data.get('session_id')}")
            else:
                print("❌ WebSocket Connection Failed")
                return False

            # Test Agent Interaction (Supervisor Query)
            print("\n🤖 Testing Agent Interaction (Supervisor)...")
            query = {"action": "query", "data": {"query": "Hello, are you working?"}}
            await websocket.send(json.dumps(query))
            
            # Wait for response (might take a few messages for progress)
            timeout = 30
            start_time = asyncio.get_event_loop().time()
            
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                try:
                    response = await asyncio.wait_for(websocket.recv(), timeout=5)
                    msg = json.loads(response)
                    # print(f"   Received: {msg.get('type')} - {msg.get('status')}")
                    
                    if msg.get("type") == "agent_complete":
                        print("✅ Agent Response Received")
                        print(f"   Result: {str(msg.get('data'))[:100]}...")
                        return True
                    elif msg.get("type") == "error":
                        print(f"❌ Agent Error: {msg.get('message')}")
                        return False
                        
                except asyncio.TimeoutError:
                    # print("   Waiting for response...")
                    continue
            
            print("❌ Agent Response Timeout (Total time exceeded)")
            return False
            
            return False

    except Exception as e:
        print(f"❌ WebSocket Error: {e}")
        return False

def verify_backend():
    print("\n📡 Verifying Backend API...")
    try:
        # Health Check
        resp = requests.get("http://localhost:8000/health")
        if resp.status_code == 200:
            print("✅ Backend Health Check Passed")
        else:
            print(f"❌ Backend Health Check Failed: {resp.status_code}")
            return False

        # Database Stats
        resp = requests.get("http://localhost:8000/stats") 
            
        if resp.status_code == 200:
            data = resp.json()
            print("✅ Database Connection Verified")
            # The structure of /stats response is different from what was expected
            # It returns {"data": {"database": {...}, ...}}
            db_stats = data.get("data", {}).get("database", {})
            print(f"   Documents: {db_stats.get('personal_documents', 'N/A')}")
        else:
            print(f"❌ Database Stats Failed: {resp.status_code}")
            return False
            
        return True
    except Exception as e:
        print(f"❌ Backend Error: {e}")
        return False

def verify_frontend():
    print("\n🎨 Verifying Frontend...")
    try:
        resp = requests.get("http://localhost:7860")
        if resp.status_code == 200:
            print("✅ Frontend Accessible")
        else:
            print(f"❌ Frontend Error: {resp.status_code}")
            return False
        return True
    except Exception as e:
        print(f"❌ Frontend Connection Error: {e}")
        return False

async def main():
    print("="*50)
    print("🚀 SYSTEM VERIFICATION")
    print("="*50)
    
    backend_ok = verify_backend()
    frontend_ok = verify_frontend()
    ws_ok = await verify_websocket()
    
    print("\n" + "="*50)
    if backend_ok and frontend_ok and ws_ok:
        print("✅ ALL SYSTEMS GO! The project is fully functional.")
    else:
        print("⚠️  SOME CHECKS FAILED. See details above.")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())
