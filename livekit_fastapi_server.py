import asyncio
import logging
import os
from typing import Optional, Dict, Any
import json
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import subprocess

from livekit_tts_service import LiveKitTTSService
from enhanced_tts_service import EnhancedTTSService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
LIVEKIT_URL = os.getenv("LIVEKIT_URL", "wss://your-livekit-server.com")
LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY", "your-api-key")
LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET", "your-api-secret")

# Initialize services
enhanced_tts = EnhancedTTSService()
livekit_service = LiveKitTTSService(LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET)

# FastAPI app
app = FastAPI(
    title="LiveKit Enhanced TTS API",
    version="1.0.0",
    description="Real-time TTS with LiveKit integration and OpenAI compatibility"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------- Pydantic Models --------------------

class TTSRequest(BaseModel):
    text: str
    voice: Optional[str] = "default"
    speed: Optional[float] = 1.0
    format: Optional[str] = "mp3"

class LiveKitTTSRequest(BaseModel):
    room_name: str
    text: str
    voice: Optional[str] = "default"
    speed: Optional[float] = 1.0
    broadcast: Optional[bool] = True

class CreateRoomRequest(BaseModel):
    room_name: str
    participant_name: Optional[str] = "user"

class JoinRoomRequest(BaseModel):
    room_name: str
    participant_name: str

class OpenAITTSRequest(BaseModel):
    model: str = "tts-1"
    input: str
    voice: str = "alloy"
    response_format: Optional[str] = "mp3"
    speed: Optional[float] = 1.0

# -------------------- API Routes --------------------

@app.get("/")
async def root():
    return {
        "service": "LiveKit Enhanced TTS API",
        "version": "1.0.0",
        "features": [
            "Real-time audio streaming with LiveKit",
            "Hindi and English TTS",
            "OpenAI SDK compatibility",
            "WebSocket real-time communication",
            "Room-based audio broadcasting"
        ],
        "endpoints": {
            "standard_tts": "/tts",
            "livekit_tts": "/livekit/tts",
            "openai_compatible": "/v1/audio/speech",
            "create_room": "/livekit/rooms",
            "create_room_node": "/livekit/rooms/node",
            "join_room": "/livekit/join",
            "health": "/health"
        }
    }

@app.post("/tts")
async def standard_tts(request: TTSRequest):
    try:
        audio_file = enhanced_tts.text_to_speech(
            text=request.text,
            voice=request.voice or "default",
            speed=request.speed or 1.0,
            output_format=request.format or "mp3"
        )

        if not audio_file:
            raise HTTPException(status_code=500, detail="Failed to generate audio")

        def generate_audio():
            try:
                with open(audio_file, "rb") as f:
                    while chunk := f.read(8192):
                        yield chunk
            finally:
                if os.path.exists(audio_file):
                    os.remove(audio_file)

        media_type = "audio/mpeg" if request.format == "mp3" else "audio/wav"
        return StreamingResponse(generate_audio(), media_type=media_type)

    except Exception as e:
        logger.error(f"TTS generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/livekit/tts")
async def livekit_tts(request: LiveKitTTSRequest):
    try:
        if request.broadcast:
            return JSONResponse(await livekit_service.broadcast_tts(
                room_name=request.room_name,
                text=request.text,
                voice=request.voice,
                speed=request.speed
            ))
        else:
            return JSONResponse(await livekit_service.send_text_to_participants(
                room_name=request.room_name,
                message=request.text
            ))

    except Exception as e:
        logger.error(f"LiveKit TTS failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/audio/speech")
async def openai_compatible_tts(request: OpenAITTSRequest):
    try:
        voice_map = {"alloy": "default", "echo": "english", "fable": "hindi"}
        format_map = {"mp3": "mp3", "wav": "wav"}

        audio_file = enhanced_tts.text_to_speech(
            text=request.input,
            voice=voice_map.get(request.voice, "default"),
            speed=max(0.25, min(4.0, request.speed)),
            output_format=format_map.get(request.response_format, "mp3")
        )

        if not audio_file:
            raise HTTPException(status_code=500, detail="Failed to generate audio")

        def generate_audio():
            try:
                with open(audio_file, "rb") as f:
                    while chunk := f.read(8192):
                        yield chunk
            finally:
                if os.path.exists(audio_file):
                    os.remove(audio_file)

        media_type = "audio/mpeg" if request.response_format == "mp3" else "audio/wav"
        return StreamingResponse(generate_audio(), media_type=media_type)

    except Exception as e:
        logger.error(f"OpenAI TTS failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/livekit/rooms")
async def create_room(request: CreateRoomRequest):
    try:
        room_info = await livekit_service.create_room(request.room_name)
        await livekit_service.join_room_as_bot(request.room_name)
        connection_info = livekit_service.get_connection_info(request.room_name, request.participant_name or "user")

        return {
            "room": room_info,
            "connection": connection_info,
            "bot_joined": True
        }

    except Exception as e:
        logger.error(f"Failed to create room: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/livekit/rooms/node")
async def create_room_node(request: Request):
    try:
        data = await request.json()
        room_name = data.get("room_name", "demo-room")
        participant_name = data.get("participant_name", "guest")

        result = subprocess.run(
            ["node", "livekit-node/createRoom.js", room_name, participant_name],
            capture_output=True, text=True
        )

        if result.returncode != 0:
            return {"success": False, "error": result.stderr.strip()}

        return {
            "success": True,
            "output": result.stdout.strip()
        }

    except Exception as e:
        return {"success": False, "error": str(e)}

@app.post("/livekit/join")
async def join_room(request: JoinRoomRequest):
    try:
        connection_info = livekit_service.get_connection_info(
            request.room_name,
            request.participant_name
        )
        return connection_info

    except Exception as e:
        logger.error(f"Failed to join room: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    try:
        tts_healthy = enhanced_tts.health_check()
        return {
            "status": "healthy" if tts_healthy else "degraded",
            "tts_service": "healthy" if tts_healthy else "unhealthy",
            "livekit_configured": bool(LIVEKIT_API_KEY and LIVEKIT_API_SECRET)
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# -------------------- Run server if needed --------------------
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
