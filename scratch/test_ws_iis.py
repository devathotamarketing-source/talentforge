import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://127.0.0.1:8000/notifications/ws/64c0b758-2e9c-4b88-80ce-4d2ec88131df"
    print(f"Connecting to {uri}...")
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected successfully!")
            try:
                # Wait for the server to close it or send something
                message = await websocket.recv()
                print(f"Received: {message}")
            except websockets.exceptions.ConnectionClosed as e:
                print(f"\nConnection closed by server!")
                print(f"Close Code: {e.code}")
                print(f"Close Reason: {e.reason}")
    except Exception as e:
        print(f"\nFailed to connect entirely: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())
