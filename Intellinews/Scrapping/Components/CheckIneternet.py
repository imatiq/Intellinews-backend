import socket
import asyncio

async def wait_for_internet(retry_delay=10):
    while True:
        try:
            # Try connecting to a reliable server
            socket.create_connection(("8.8.8.8", 53), timeout=3)
            return
        except OSError:
            print("⚠️ No internet... retrying in", retry_delay, "seconds")
            await asyncio.sleep(retry_delay)
