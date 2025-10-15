import os
import tempfile
import logging
import re
import uuid
from typing import Optional, List, Dict, Any

try:
    from gtts import gTTS
    from pydub import AudioSegment
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False
    logging.warning("gTTS not available. Install with: pip install gTTS pydub")

class EnhancedTTSService:
    """Enhanced Text-to-Speech service with bilingual support"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.temp_dir = tempfile.gettempdir()
        self.models = {
            "gtts": {
                "name": "Google Text-to-Speech",
                "available": GTTS_AVAILABLE,
                "supports_hindi": True,
                "supports_english": True,
                "indian_accent": True,
                "streaming": True
            }
        }
        self._initialize_models()

    def _initialize_models(self):
        if GTTS_AVAILABLE:
            self.logger.info("Google Text-to-Speech (gTTS) initialized successfully")
        else:
            self.logger.warning("No TTS models available")

    def _detect_language(self, text: str) -> str:
        """Detect if the text is Hindi or English based on Unicode block"""
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        return 'hi' if hindi_pattern.search(text) else 'en'

    def text_to_speech(self, text: str, voice: str = "default", 
                       speed: float = 1.0, output_format: str = "mp3") -> Optional[str]:
        if not text.strip():
            raise ValueError("Text cannot be empty")

        if not GTTS_AVAILABLE:
            raise Exception("TTS service not available")

        detected_lang = self._detect_language(text)
        if voice.lower() == "hindi":
            tts_lang = "hi"
        elif voice.lower() == "english":
            tts_lang = "en"
        else:
            tts_lang = detected_lang

        slow_speech = speed < 0.8
        file_id = str(uuid.uuid4())
        mp3_path = os.path.join(self.temp_dir, f"tts_audio_{file_id}.mp3")
        output_path = os.path.join(self.temp_dir, f"tts_audio_{file_id}.{output_format}")

        try:
            self.logger.info(f"[DEBUG] Generating TTS | lang: {tts_lang}, speed: {speed}, chars: {len(text)}, text: {text[:100]}")


            
            try:
                tts = gTTS(text=text, lang=tts_lang, slow=slow_speech)
            except Exception as gtts_error:
                self.logger.error(f"[ERROR] gTTS creation failed for lang={tts_lang}: {gtts_error}")
                raise

            tts.save(mp3_path)
            self.logger.info(f"[DEBUG] MP3 saved to: {mp3_path}")


            if output_format == 'wav':
                audio = AudioSegment.from_mp3(mp3_path)
                if speed != 1.0 and not slow_speech:
                    audio = audio.speedup(playback_speed=speed)
                audio.export(output_path, format="wav")
                os.remove(mp3_path)
            elif speed != 1.0 and not slow_speech:
                audio = AudioSegment.from_mp3(mp3_path)
                audio = audio.speedup(playback_speed=speed)
                audio.export(output_path, format="mp3")
                os.remove(mp3_path)
            else:
                output_path = mp3_path

            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                self.logger.info(f"TTS success: {output_path}")
                return output_path
            else:
                self.logger.error("Generated audio file is empty.")
                return None

        except Exception as e:
            self.logger.error(f"TTS failed for lang '{tts_lang}': {str(e)}")
            for path in [mp3_path, output_path]:
                if path and os.path.exists(path):
                    os.remove(path)
            raise

    def get_audio_stream(self, audio_file_path: str):
        """Stream audio file in chunks"""
        try:
            with open(audio_file_path, 'rb') as f:
                while chunk := f.read(8192):
                    yield chunk
        except Exception as e:
            self.logger.error(f"Audio streaming error: {str(e)}")
            raise

    def get_available_voices(self) -> List[Dict[str, Any]]:
        return [
            {"id": "hindi", "name": "Hindi Voice", "language": "hi", "gender": "neutral", "accent": "indian"},
            {"id": "english", "name": "English Voice", "language": "en", "gender": "neutral", "accent": "neutral"},
            {"id": "default", "name": "Auto-detect", "language": "auto", "gender": "neutral", "accent": "auto"}
        ]

    def get_model_capabilities(self) -> Dict[str, Any]:
        return {
            "languages": ["hi", "en"],
            "voices": ["default", "hindi", "english"],
            "formats": ["mp3", "wav"],
            "speed_range": [0.25, 4.0],
            "max_text_length": 5000,
            "streaming_support": True,
            "bilingual_support": True,
            "indian_accent": True
        }

    def health_check(self) -> bool:
        if not GTTS_AVAILABLE:
            return False
        try:
            for text, lang in [("Hello", "en"), ("नमस्ते", "hi")]:
                out = self.text_to_speech(text, voice=lang)
                if not out or not os.path.exists(out):
                    return False
                os.remove(out)
            return True
        except Exception as e:
            self.logger.error(f"Health check failed: {str(e)}")
            return False

    def get_model_info(self) -> Dict[str, Any]:
        return {
            "model_name": "Enhanced gTTS with Bilingual Support",
            "version": "2.0",
            "available": GTTS_AVAILABLE,
            "models": self.models,
            "capabilities": self.get_model_capabilities(),
            "voices": self.get_available_voices()
        }
