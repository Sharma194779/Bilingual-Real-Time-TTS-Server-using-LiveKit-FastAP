import httpx
import jwt
import time
import asyncio

LIVEKIT_URL = "wss://tts-j5phd9su.livekit.cloud"
API_KEY = "APIcKjTUwAjtcCA"
API_SECRET = "Le60IuWeHTyCa0Il4eqbJWNZOLyCRdghoGiBUSm6MzyA"

def create_jwt():
    now = int(time.time())
    payload = {
        "iss": API_KEY,
        "sub": "admin",
        "iat": now,
        "exp": now + 3600,
        "video": {
            "roomCreate": True,
            "roomList": True,
            "roomAdmin": True
        }
    }
    return jwt.encode(payload, API_SECRET, algorithm="HS256")

async def create_room():
    token = create_jwt()
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{LIVEKIT_URL}/twirp/livekit.RoomService/CreateRoom",
            headers=headers,
            json={"name": "test-room"}
        )
        print("Status:", resp.status_code)
        print("Response:", resp.json())

asyncio.run(create_room())
