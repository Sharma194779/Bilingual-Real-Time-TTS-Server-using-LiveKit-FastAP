#!/usr/bin/env python3
import os
import subprocess
from dotenv import load_dotenv
from livekit_fastapi_server import app  # Import app at top-level for uvicorn
from fastapi import Request, APIRouter, HTTPException

# Load environment variables
load_dotenv()

router = APIRouter()

# Endpoint to create room using Node.js
@router.post("/livekit/rooms")
async def create_room(request: Request):
    try:
        body = await request.json()
        room_name = body.get("room_name")
        participant_name = body.get("participant_name")

        if not room_name or not participant_name:
            raise HTTPException(status_code=400, detail="room_name and participant_name are required")

        print("🛠 Calling createRoom.js via Node.js...")
        result = subprocess.run(
            ['node', 'livekit-node/createRoom.js'],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            print("✅ Room creation succeeded")
            return {"status": "success", "output": result.stdout}
        else:
            print("❌ Room creation failed")
            raise HTTPException(status_code=500, detail=result.stderr)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Attach the router to FastAPI
app.include_router(router)

# Optional: Configure FastAPI server on startup
@app.on_event("startup")
async def startup_event():
    print("=" * 50)
    print("LiveKit Enhanced TTS Server")
    print("=" * 50)
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    print(f"Server URL: http://localhost:{port}")
    print(f"API Docs: http://localhost:{port}/docs")
    print(f"Web Client: Open livekit_web_client.html")
    print(f"Debug Mode: {debug}")
    print("=" * 50)
    print("Features:")
    print("✓ Real-time audio streaming with LiveKit")
    print("✓ Hindi and English TTS")
    print("✓ OpenAI SDK compatibility")
    print("✓ WebSocket communication")
    print("=" * 50)

# If running directly (optional)
if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="debug" if debug else "info",
        reload=debug
    )
