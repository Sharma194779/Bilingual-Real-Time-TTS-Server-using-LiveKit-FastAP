// createRoom.js
const { RoomServiceClient } = require('livekit-server-sdk');
require('dotenv').config();

const host = process.env.LIVEKIT_URL; // Example: https://your-livekit-url
const apiKey = process.env.LIVEKIT_API_KEY;
const apiSecret = process.env.LIVEKIT_API_SECRET;

async function createRoom() {
  const roomService = new RoomServiceClient(host, apiKey, apiSecret);

  try {
    const room = await roomService.createRoom({
      name: 'test-room',
      emptyTimeout: 30 * 60, // 30 mins
      maxParticipants: 10,
    });
    console.log('✅ Room created:', room);
  } catch (error) {
    console.error('❌ Error creating room:', error.message);
  }
}

createRoom();
