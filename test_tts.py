#!/usr/bin/env python3
import os
import sys
import requests
import json
import time
import subprocess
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
    print("Testing LiveKit room creation via Node.js...")
    try:
        result = subprocess.run(["node", "livekit-node/createRoom.js"], capture_output=True, text=True, check=True)
        output = result.stdout.strip()
        if "Room created successfully" in output:
            print("✓ Room creation via Node.js succeeded")
            return True
        else:
            print("✗ Room creation output unexpected:")
            print(output)
            return False
    except subprocess.CalledProcessError as e:
        print(f"✗ Room creation via Node.js failed:\n{e.stdout}\n{e.stderr}")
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
