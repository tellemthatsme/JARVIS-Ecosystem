import asyncio
import os
from loguru import logger
from faster_whisper import WhisperModel
import soundfile as sf

# Fallback TTS: edge-tts is a free way to get natural voices from Microsoft
try:
    import edge_tts
except ImportError:
    edge_tts = None

try:
    from kokoro_onnx import Kokoro
except ImportError:
    Kokoro = None

class JarvisVoiceEngine:
    """
    Handles completely offline, free, and ultra-fast STT and TTS.
    Features dual-mode TTS: Kokoro (Local) or Edge-TTS (Free API Fallback).
    """
    def __init__(self, stt_model_size="tiny.en", device="cpu"):
        logger.info(f"Loading Faster-Whisper ({stt_model_size}) on {device}...")
        self.stt_model = WhisperModel(stt_model_size, device=device, compute_type="int8")
        
        # Load Local Kokoro if available
        if Kokoro:
            try:
                self.tts_model = Kokoro("models/kokoro-v0_19.onnx", "models/voices.bin")
                logger.success("Kokoro local TTS loaded.")
            except Exception:
                self.tts_model = None
        else:
            self.tts_model = None
            
        if not self.tts_model and edge_tts:
            logger.info("Using Edge-TTS as fallback voice engine.")

    async def speak_text(self, text, voice="en-AU-WilliamNeural"):
        """
        Synthesizes speech. Tries local Kokoro first, falls back to Edge-TTS.
        """
        output_file = "jarvis/content_output/response.wav"
        
        if self.tts_model:
            logger.info("Synthesizing with Kokoro (Local)...")
            audio, sample_rate = self.tts_model.create(text, voice="af_bella", speed=1.0)
            sf.write(output_file, audio, sample_rate)
            return output_file
        
        elif edge_tts:
            logger.info("Synthesizing with Edge-TTS (Free API)...")
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_file)
            logger.success(f"Speech saved to {output_file}")
            return output_file
        
        else:
            logger.error("No TTS engine available. Install 'edge-tts' for free cloud voice.")
            return None

if __name__ == "__main__":
    engine = JarvisVoiceEngine()
    # To test: asyncio.run(engine.speak_text("Welcome back, Commander."))
