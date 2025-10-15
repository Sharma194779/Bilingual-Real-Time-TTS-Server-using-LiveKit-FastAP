import asyncio
import logging
import os
import tempfile
import uuid
import re
from typing import Optional, Dict, Any
import json
import httpx

from livekit import rtc
from livekit.api import AccessToken, VideoGrants
from enhanced_tts_service import EnhancedTTSService
import aiofiles

class LiveKitTTSService:
    """LiveKit-integrated TTS service for real-time audio streaming"""

    def __init__(self, livekit_url: str, api_key: str, api_secret: str):
        self.livekit_url = livekit_url
        self.api_key = api_key
        self.api_secret = api_secret
        self.tts_service = EnhancedTTSService()
        self.logger = logging.getLogger(__name__)
        self.active_rooms = {}

    def create_access_token(self, room_name: str, participant_name: str) -> str:
        """Create access token for LiveKit room"""
        token = AccessToken(self.api_key, self.api_secret)
        token.with_identity(participant_name)
        token.with_name(participant_name)
        grants = VideoGrants(
        room_join=True,
        room=room_name,
        can_publish=True,
        can_subscribe=True,
        room_create=True  # ✅ THIS IS IMPORTANT
    )
        token.with_grants(grants
            
        )
        return token.to_jwt()

    def create_jwt(self) -> str:
        """Generate JWT for REST API"""
        token = AccessToken(self.api_key, self.api_secret)
        token.with_grants(VideoGrants(room_create=True))
        return token.to_jwt()

    async def create_room(self, room_name: str) -> Dict[str, Any]:
        """Create a new LiveKit room using REST API"""
        try:
            headers = {
                "Authorization": f"Bearer {self.create_jwt()}",
                "Content-Type": "application/json"
            }

            payload = {
                "name": room_name,
                "empty_timeout": 600,
                "max_participants": 50
            }

            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.livekit_url.replace('wss://', 'https://')}/twirp/livekit.RoomService/CreateRoom",
                    json=payload,
                    headers=headers,
                    timeout=10
                )

            if response.status_code != 200:
                self.logger.error(f"CreateRoom failed: {response.text}")
                raise Exception(f"CreateRoom failed: {response.text}")

            data = response.json()
            self.logger.info(f"Room created: {data.get('name')}")
            return {
                "room_name": data.get("name"),
                "room_sid": data.get("sid"),
                "creation_time": data.get("creation_time"),
                "num_participants": data.get("num_participants")
            }

        except Exception as e:
            self.logger.error(f"Failed to create room {room_name}: {str(e)}")
            raise

    async def join_room_as_bot(self, room_name: str, bot_name: str = "TTS-Bot"):
        """Join room as TTS bot participant"""
        try:
            token = self.create_access_token(room_name, bot_name)
            room = rtc.Room()

            @room.on("participant_connected")
            def on_participant_connected(participant: rtc.RemoteParticipant):
                self.logger.info(f"Participant connected: {participant.identity}")

            @room.on("data_received")
            def on_data_received(data: rtc.DataPacket):
                try:
                    message = json.loads(data.data.decode())
                    if message.get("type") == "tts_request":
                        asyncio.create_task(self.handle_tts_request(room, message))
                except Exception as e:
                    self.logger.error(f"Error processing data: {str(e)}")

            await room.connect(self.livekit_url, token)
            self.active_rooms[room_name] = room
            self.logger.info(f"Bot joined room: {room_name}")
            return room

        except Exception as e:
            self.logger.error(f"Failed to join room {room_name}: {str(e)}")
            raise

    async def handle_tts_request(self, room: rtc.Room, message: Dict[str, Any]):
        """Handle TTS request from room participant"""
        try:
            text = message.get("text", "")
            voice = message.get("voice", "default")
            speed = message.get("speed", 1.0)
            participant_id = message.get("participant_id")

            if not text:
                return

            self.logger.info(f"Processing TTS request: {text[:50]}...")

            audio_file = await asyncio.get_event_loop().run_in_executor(
                None,
                self.tts_service.text_to_speech,
                text, voice, speed, "wav"
            )

            if audio_file:
                await self.stream_audio_to_room(room, audio_file, participant_id)
                try:
                    os.remove(audio_file)
                except:
                    pass

        except Exception as e:
            self.logger.error(f"Error handling TTS request: {str(e)}")

    async def stream_audio_to_room(self, room: rtc.Room, audio_file: str, target_participant: str = None):
        """Stream generated audio to LiveKit room"""
        try:
            source = rtc.AudioSource(sample_rate=22050, num_channels=1)
            track = rtc.LocalAudioTrack.create_audio_track("tts-audio", source)
            publication = await room.local_participant.publish_track(track)
            self.logger.info("Published audio track to room")

            async with aiofiles.open(audio_file, 'rb') as f:
                await f.seek(44)  # Skip WAV header
                chunk_size = 1024

                while True:
                    chunk = await f.read(chunk_size)
                    if not chunk:
                        break

                    frame = rtc.AudioFrame.create(
                        sample_rate=22050,
                        num_channels=1,
                        samples_per_channel=len(chunk) // 2
                    )

                    await source.capture_frame(frame)
                    await asyncio.sleep(0.02)

            await room.local_participant.unpublish_track(publication.sid)
            self.logger.info("Finished streaming audio")

        except Exception as e:
            self.logger.error(f"Error streaming audio: {str(e)}")

    async def broadcast_tts(self, room_name: str, text: str, voice: str = "default", speed: float = 1.0):
        """Broadcast TTS audio to all participants in room"""
        try:
            room = self.active_rooms.get(room_name)
            if not room:
                raise Exception(f"Room {room_name} not found")

            audio_file = await asyncio.get_event_loop().run_in_executor(
                None,
                self.tts_service.text_to_speech,
                text, voice, speed, "wav"
            )

            if audio_file:
                await self.stream_audio_to_room(room, audio_file)
                try:
                    os.remove(audio_file)
                except:
                    pass
                return {"status": "success", "message": "Audio broadcasted"}
            else:
                return {"status": "error", "message": "Failed to generate audio"}

        except Exception as e:
            self.logger.error(f"Broadcast failed: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def send_text_to_participants(self, room_name: str, message: str):
        """Send text message to all participants"""
        try:
            room = self.active_rooms.get(room_name)
            if not room:
                raise Exception(f"Room {room_name} not found")

            data = json.dumps({
                "type": "text_message",
                "message": message,
                "sender": "TTS-Bot"
            }).encode()

            await room.local_participant.publish_data(data)
            return {"status": "success"}

        except Exception as e:
            self.logger.error(f"Failed to send message: {str(e)}")
            return {"status": "error", "message": str(e)}

    async def cleanup_room(self, room_name: str):
        """Cleanup and leave room"""
        try:
            if room_name in self.active_rooms:
                room = self.active_rooms[room_name]
                await room.disconnect()
                del self.active_rooms[room_name]
                self.logger.info(f"Left room: {room_name}")

        except Exception as e:
            self.logger.error(f"Error cleaning up room {room_name}: {str(e)}")

    def get_connection_info(self, room_name: str, participant_name: str) -> Dict[str, str]:
        """Get connection information for client"""
        token = self.create_access_token(room_name, participant_name)
        return {
            "url": self.livekit_url,
            "token": token,
            "room_name": room_name,
            "participant_name": participant_name
        }
