import asyncio
import websockets

async def test_ws():
    uri = "ws://127.0.0.1:8000/notifications/ws/64c0b758-2e9c-4b88-80ce-4d2ec88131df"
    try:
        print(f"Connecting to {uri}")
        async with websockets.connect(uri) as websocket:
            print("Connected successfully!")
            
            # Wait a few seconds to see if the connection drops
            for i in range(5):
                print(f"Waiting... {i}s")
                await asyncio.sleep(1)
                
            print("Connection remained open for 5 seconds without dropping!")
            
    except websockets.exceptions.ConnectionClosed as e:
        print(f"Connection closed unexpectedly: {e}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_ws())
