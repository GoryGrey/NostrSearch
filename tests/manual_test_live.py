import asyncio
import json
import websockets
import time

async def test_live_relay():
    relay = "wss://nos.lol"
    print(f"Connecting to {relay}...")
    try:
        async with websockets.connect(relay) as ws:
            sub_id = "test_sub"
            # Request 10 recent kind 1 events
            req = ["REQ", sub_id, {"kinds": [1], "limit": 10}]
            await ws.send(json.dumps(req))
            
            print("Waiting for events...")
            count = 0
            async for message in ws:
                msg = json.loads(message)
                if msg[0] == "EVENT":
                    event = msg[2]
                    print(f"Received event {event['id'][:8]} by {event['pubkey'][:8]}: {event['content'][:50]}...")
                    count += 1
                if count >= 5 or msg[0] == "EOSE":
                    break
            print(f"Successfully received {count} events.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_live_relay())
