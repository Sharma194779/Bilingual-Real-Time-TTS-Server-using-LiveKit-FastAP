# LiveKit Enhanced TTS Application

Real-time Text-to-Speech application with LiveKit integration, supporting Hindi and English with OpenAI SDK compatibility.

## Quick Start

1. **Setup Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure LiveKit**
   - Edit `.env` file with your LiveKit credentials
   - Get credentials from https://cloud.livekit.io

3. **Run Server**
   ```bash
   python run_server.py
   ```

4. **Test Installation**
   ```bash
   python test_tts.py
   ```

5. **Open Web Client**
   - Open `livekit_web_client.html` in your browser
   - Access API docs at http://localhost:8000/docs

## Features

- Real-time audio streaming with LiveKit WebRTC
- Bilingual TTS (Hindi + English) with automatic detection
- OpenAI SDK compatibility (`/v1/audio/speech`)
- WebSocket real-time communication
- Room-based audio broadcasting
- Multiple audio formats (MP3, WAV)
- Voice selection and speed control

## API Endpoints

- **Standard TTS**: `POST /tts`
- **LiveKit TTS**: `POST /livekit/tts`
- **OpenAI Compatible**: `POST /v1/audio/speech`
- **Room Management**: `POST /livekit/rooms`
- **Health Check**: `GET /health`

## VS Code Integration

- Launch configurations in `.vscode/launch.json`
- Build tasks in `.vscode/tasks.json`
- Debug with F5 or Run > Start Debugging

## Testing

```bash
# Run all tests
python test_tts.py

# Test specific features
curl http://localhost:8000/health
```

## Deployment

```bash
# Production mode
gunicorn -w 4 -k uvicorn.workers.UvicornWorker livekit_fastapi_server:app
```

## OpenAI SDK Usage

```python
from openai import OpenAI

client = OpenAI(
    api_key="not-needed",
    base_url="http://localhost:8000/v1"
)

response = client.audio.speech.create(
    model="tts-1",
    voice="fable",  # Hindi preference
    input="नमस्ते Hello mixed text!",
    response_format="mp3"
)
```

## File Structure

```
├── .env                        # Environment configuration
├── .vscode/                    # VS Code settings
├── enhanced_tts_service.py     # Core TTS engine
├── livekit_tts_service.py      # LiveKit integration
├── livekit_fastapi_server.py   # Main API server
├── livekit_web_client.html     # Web interface
├── run_server.py              # Server launcher
├── test_tts.py                # Test suite
└── requirements.txt           # Dependencies
```

Ready for development and production deployment!
