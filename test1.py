import asyncio
import websockets
import json

async def stream_audio():
    session_id=input("session_id:")
    capability=input("capability:")
    uri = "ws://localhost:8000/ws/"+session_id+"?role=teacher"

    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({
            "type": "config",
            "capability": capability
        }))
        
        with open("audio.pcm", "rb") as f:
            while True:
                chunk = f.read(4096)
                if not chunk:
                    print("break")
                    break
                print("not empty")
                await ws.send(chunk)
                await asyncio.sleep(0.1)  # simulate streaming

asyncio.run(stream_audio())