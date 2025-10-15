import os
from dotenv import load_dotenv
from livekit import RoomServiceClient
from livekit import RoomCreateRequest

# Load credentials
load_dotenv()

url = os.getenv("LIVEKIT_URL")  # e.g., https://yourdomain.livekit.cloud
api_key = os.getenv("LIVEKIT_API_KEY")
api_secret = os.getenv("LIVEKIT_API_SECRET")

try:
    print("✅ Connecting to LiveKit:", url)
    room_service = RoomServiceClient(url, api_key, api_secret)
    
    request = RoomCreateRequest(name="test-room")
    room = room_service.create_room(request)
    
    print("✅ Room created successfully!")
    print(room)
except Exception as e:
    print("❌ Failed to create room:", str(e))
