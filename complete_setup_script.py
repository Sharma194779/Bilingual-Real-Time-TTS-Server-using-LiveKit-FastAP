#!/usr/bin/env python3
"""
Complete LiveKit TTS Setup Script
Automates the entire setup process for VS Code deployment
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(cmd, description=""):
    """Run a command and handle errors"""
    print(f"Running: {description or cmd}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        if e.stderr:
            print(f"Error details: {e.stderr}")
        return False

def create_project_structure():
    """Create the complete project structure"""
    directories = [
        ".vscode",
        "static/css",
        "static/js", 
        "templates"
    ]
    
    for dir_name in directories:
        Path(dir_name).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {dir_name}")

def create_env_file():
    """Create environment file template"""
    env_content = """# LiveKit Configuration
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=APIxxxxxxx
LIVEKIT_API_SECRET=your-secret-key
PORT=8000
DEBUG=true

# Optional: OpenAI API Key for comparison
# OPENAI_API_KEY=your-openai-key
"""
    
    with open(".env", "w", encoding="utf-8") as f:
        f.write(env_content)
    print("Created .env file template")

def create_gitignore():
    """Create gitignore file"""
    gitignore_content = """.env
venv/
__pycache__/
*.pyc
*.pyo
*.pyd
*.log
.DS_Store
node_modules/
*.wav
*.mp3
temp_audio_*
.pytest_cache/
.coverage
htmlcov/
"""
    
    with open(".gitignore", "w", encoding="utf-8") as f:
        f.write(gitignore_content)
    print("Created .gitignore file")

def create_vscode_config():
    """Create VS Code configuration files"""
    
    # Launch configuration
    launch_config = """{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Launch LiveKit TTS Server",
            "type": "python",
            "request": "launch",
            "program": "run_server.py",
            "console": "integratedTerminal",
            "envFile": "${workspaceFolder}/.env",
            "cwd": "${workspaceFolder}"
        },
        {
            "name": "Debug FastAPI",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["livekit_fastapi_server:app", "--host", "0.0.0.0", "--port", "8000", "--reload"],
            "envFile": "${workspaceFolder}/.env",
            "console": "integratedTerminal"
        },
        {
            "name": "Test TTS Service",
            "type": "python",
            "request": "launch",
            "program": "test_tts.py",
            "envFile": "${workspaceFolder}/.env",
            "console": "integratedTerminal"
        }
    ]
}"""
    
    # Tasks configuration
    tasks_config = """{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "Install Dependencies",
            "type": "shell",
            "command": "pip",
            "args": ["install", "-r", "requirements.txt"],
            "group": "build",
            "problemMatcher": []
        },
        {
            "label": "Start Server",
            "type": "shell",
            "command": "python",
            "args": ["run_server.py"],
            "group": "build",
            "problemMatcher": []
        },
        {
            "label": "Run Tests",
            "type": "shell",
            "command": "python",
            "args": ["test_tts.py"],
            "group": "test",
            "problemMatcher": []
        },
        {
            "label": "Format Code",
            "type": "shell",
            "command": "black",
            "args": [".", "--line-length", "88"],
            "group": "build",
            "problemMatcher": []
        }
    ]
}"""
    
    with open(".vscode/launch.json", "w", encoding="utf-8") as f:
        f.write(launch_config)
    
    with open(".vscode/tasks.json", "w", encoding="utf-8") as f:
        f.write(tasks_config)
    
    print("Created VS Code configuration files")

def create_requirements_file():
    """Create requirements.txt file"""
    requirements = """flask==3.0.3
fastapi==0.115.13
uvicorn==0.34.3
gtts==2.5.4
pydub==0.25.1
python-multipart==0.0.20
openai==1.88.0
livekit==1.0.10
livekit-api==1.0.3
websockets==15.0.1
aiofiles==24.1.0
python-dotenv==1.0.0
gunicorn==23.0.0
black==23.12.1
pytest==7.4.3
requests==2.32.4
"""
    
    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write(requirements)
    print("Created requirements.txt")

def create_run_server():
    """Create server launcher script"""
    run_server_content = """#!/usr/bin/env python3
import os
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    # Import the FastAPI app
    from livekit_fastapi_server import app
    
    port = int(os.getenv("PORT", 8000))
    debug = os.getenv("DEBUG", "false").lower() == "true"
    
    print("=" * 50)
    print("LiveKit Enhanced TTS Server")
    print("=" * 50)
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
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="debug" if debug else "info",
        reload=debug
    )

if __name__ == "__main__":
    main()
"""
    
    with open("run_server.py", "w", encoding="utf-8") as f:
        f.write(run_server_content)
    print("Created run_server.py")

def create_test_script():
    """Create comprehensive test script"""
    test_content = """#!/usr/bin/env python3
import os
import sys
import requests
import json
import time
from pathlib import Path

# Test configuration
API_BASE = "http://localhost:8000"
TEST_ROOM = "test-room-123"

def test_health_check():
    print("Testing health check...")
    try:
        response = requests.get(f"{API_BASE}/health")
        data = response.json()
        print(f"Health Status: {data.get('status')}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_standard_tts():
    print("Testing standard TTS...")
    try:
        response = requests.post(f"{API_BASE}/tts", json={
            "text": "Hello world! This is a test.",
            "voice": "english",
            "format": "mp3"
        })
        
        if response.status_code == 200:
            with open("test_output.mp3", "wb") as f:
                f.write(response.content)
            print("✓ Standard TTS test passed")
            return True
        else:
            print(f"Standard TTS failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Standard TTS test failed: {e}")
        return False

def test_hindi_tts():
    print("Testing Hindi TTS...")
    try:
        response = requests.post(f"{API_BASE}/tts", json={
            "text": "नमस्ते, यह एक परीक्षण है।",
            "voice": "hindi",
            "format": "wav"
        })
        
        if response.status_code == 200:
            with open("hindi_test.wav", "wb") as f:
                f.write(response.content)
            print("✓ Hindi TTS test passed")
            return True
        else:
            print(f"Hindi TTS failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Hindi TTS test failed: {e}")
        return False

def test_openai_compatibility():
    print("Testing OpenAI compatibility...")
    try:
        response = requests.post(f"{API_BASE}/v1/audio/speech", json={
            "model": "tts-1",
            "input": "OpenAI compatibility test",
            "voice": "alloy",
            "response_format": "mp3"
        })
        
        if response.status_code == 200:
            with open("openai_test.mp3", "wb") as f:
                f.write(response.content)
            print("✓ OpenAI compatibility test passed")
            return True
        else:
            print(f"OpenAI test failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"OpenAI compatibility test failed: {e}")
        return False

def test_livekit_room():
    print("Testing LiveKit room creation...")
    try:
        response = requests.post(f"{API_BASE}/livekit/rooms", json={
            "room_name": TEST_ROOM,
            "participant_name": "test-user"
        })
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Room created: {data.get('room', {}).get('name')}")
            return True
        else:
            print(f"Room creation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"LiveKit room test failed: {e}")
        return False

def cleanup_test_files():
    print("Cleaning up test files...")
    test_files = ["test_output.mp3", "hindi_test.wav", "openai_test.mp3"]
    for file in test_files:
        if Path(file).exists():
            Path(file).unlink()
            print(f"Removed {file}")

def main():
    print("=" * 50)
    print("LiveKit TTS Comprehensive Test Suite")
    print("=" * 50)
    
    tests = [
        test_health_check,
        test_standard_tts,
        test_hindi_tts,
        test_openai_compatibility,
        test_livekit_room
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print("-" * 30)
        time.sleep(1)
    
    print(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("✓ All tests passed! Your LiveKit TTS setup is working correctly.")
    else:
        print("✗ Some tests failed. Check the logs above for details.")
    
    cleanup_test_files()
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
"""
    
    with open("test_tts.py", "w", encoding="utf-8") as f:
        f.write(test_content)
    print("Created test_tts.py")

def create_readme():
    """Create comprehensive README"""
    readme_content = """# LiveKit Enhanced TTS Application

Real-time Text-to-Speech application with LiveKit integration, supporting Hindi and English with OpenAI SDK compatibility.

## Quick Start

1. **Setup Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\\Scripts\\activate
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
"""
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("Created README.md")

def setup_virtual_environment():
    """Setup Python virtual environment"""
    if not Path("venv").exists():
        print("Creating virtual environment...")
        if run_command("python -m venv venv", "Creating virtual environment"):
            print("✓ Virtual environment created")
        else:
            print("✗ Failed to create virtual environment")
            return False
    else:
        print("Virtual environment already exists")
    
    return True

def install_dependencies():
    """Install Python dependencies"""
    print("Installing dependencies...")
    
    # Determine activation script based on OS
    if os.name == 'nt':  # Windows
        activate_script = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/MacOS
        activate_script = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    if run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        print("✓ Dependencies installed successfully")
        return True
    else:
        print("✗ Failed to install dependencies")
        return False

def main():
    """Main setup function"""
    print("=" * 60)
    print("LiveKit Enhanced TTS - Complete Setup Script")
    print("=" * 60)
    
    # Create project structure
    create_project_structure()
    
    # Create configuration files
    create_env_file()
    create_gitignore()
    create_vscode_config()
    create_requirements_file()
    
    # Create application files
    create_run_server()
    create_test_script()
    create_readme()
    
    # Setup Python environment
    if setup_virtual_environment():
        install_dependencies()
    
    print("\n" + "=" * 60)
    print("Setup Complete!")
    print("=" * 60)
    print("Next Steps:")
    print("1. Edit .env file with your LiveKit credentials")
    print("2. Activate virtual environment:")
    if os.name == 'nt':
        print("   venv\\Scripts\\activate")
    else:
        print("   source venv/bin/activate")
    print("3. Run: python run_server.py")
    print("4. Open livekit_web_client.html in browser")
    print("5. Test with: python test_tts.py")
    print("\nAPI will be available at: http://localhost:8000")
    print("Documentation at: http://localhost:8000/docs")

if __name__ == "__main__":
    main()