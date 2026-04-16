import asyncio
import websockets

async def test():
    try:
        async with websockets.connect('ws://localhost:8000/ws/chat') as ws:
            await ws.send('hello agent')
            response = await asyncio.wait_for(ws.recv(), timeout=5)
            print('Agent:', response)
    except Exception as e:
        print('Error:', e)

asyncio.run(test())
