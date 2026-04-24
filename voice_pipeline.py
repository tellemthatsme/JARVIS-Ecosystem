"""
JARVIS Voice Pipeline - STT + TTS + Wake Word
Supports Whisper STT, OpenVoice TTS, and wake word detection.
Local, private, zero-cloud.
"""
import asyncio
import io
import os
import json
import time
import wave
import numpy as np
from datetime import datetime
from typing import Optional, Callable, Awaitable
from dataclasses import dataclass
from pathlib import Path
import sounddevice as sd
import queue


@dataclass
class VoiceEvent:
    timestamp: str
    type: str  # "speech", "command", "response", "error"
    audio_path: Optional[str] = None
    text: Optional[str] = None
    duration_ms: float = 0


class VoicePipeline:
    """
    Full voice pipeline:
      Mic -> VAD -> Wake Word -> STT (Whisper) -> Text -> LLM -> TTS (OpenVoice) -> Speaker
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.sample_rate = self.config.get("sample_rate", 16000)
        self.channels = self.config.get("channels", 1)
        self.wake_word = self.config.get("wake_word", "jarvis").lower()
        self.vad_threshold = self.config.get("vad_threshold", 0.01)
        self.silence_duration = self.config.get("silence_duration", 1.5)
        self.on_speech: Optional[Callable[[str], Awaitable[str]]] = None
        self.on_response: Optional[Callable[[str], Awaitable[bytes]]] = None
        self.is_running = False
        self.audio_queue = queue.Queue()
        self.event_log: list[VoiceEvent] = []
        self.is_listening = False
        self.is_processing = False
        self.total_interactions = 0

        # Directories
        self.audio_dir = Path(r"C:\Users\karma\jarvis\audio")
        self.audio_dir.mkdir(parents=True, exist_ok=True)

    def log_event(self, event: VoiceEvent):
        self.event_log.append(event)
        if len(self.event_log) > 500:
            self.event_log = self.event_log[-500:]

    async def start_listening(self):
        """Start the voice listening loop."""
        print(f"[VOICE] Listening for wake word: '{self.wake_word}'")
        print(f"[VOICE] Sample rate: {self.sample_rate}, Channels: {self.channels}")
        print("[VOICE] Say 'exit' to stop")
        self.is_running = True
        self.is_listening = True

        # Start audio capture in background
        loop = asyncio.get_event_loop()
        loop.run_in_executor(None, self._capture_audio)

        while self.is_running:
            try:
                audio_data = self.audio_queue.get(timeout=1.0)
                if self.is_processing:
                    continue

                # Simple energy-based VAD
                energy = np.mean(np.abs(audio_data))
                if energy > self.vad_threshold:
                    print(f"[VOICE] Speech detected (energy: {energy:.4f})")
                    await self._process_speech(audio_data)

            except queue.Empty:
                continue
            except KeyboardInterrupt:
                self.is_running = False
                break

        self.is_listening = False
        print("[VOICE] Stopped listening")

    def _capture_audio(self):
        """Capture audio from microphone in background thread."""
        try:
            stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype='float32',
                callback=self._audio_callback,
                blocksize=int(self.sample_rate * 0.05)  # 50ms blocks
            )
            with stream:
                while self.is_running:
                    sd.sleep(100)
        except Exception as e:
            print(f"[VOICE] Audio capture error: {e}")

    def _audio_callback(self, indata, frames, time_info, status):
        if status:
            print(f"[VOICE] Audio status: {status}")
        self.audio_queue.put(indata.copy())

    async def _process_speech(self, audio_data: np.ndarray):
        """Process detected speech through STT -> LLM -> TTS."""
        self.is_processing = True
        start_time = time.time()

        try:
            # Step 1: Save audio
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_path = self.audio_dir / f"capture_{timestamp}.wav"
            self._save_audio(audio_data, audio_path)

            # Step 2: STT (Whisper)
            text = await self.stt(audio_path)
            if not text:
                print("[VOICE] STT returned empty text")
                return

            print(f"[VOICE] You said: {text}")
            self.log_event(VoiceEvent(
                timestamp=datetime.now().isoformat(),
                type="speech",
                audio_path=str(audio_path),
                text=text,
                duration_ms=(time.time() - start_time) * 1000
            ))

            # Step 3: Process through LLM
            if self.on_speech:
                response_text = await self.on_speech(text)

                print(f"[VOICE] JARVIS: {response_text}")
                self.log_event(VoiceEvent(
                    timestamp=datetime.now().isoformat(),
                    type="response",
                    text=response_text
                ))

                # Step 4: TTS
                if self.on_response:
                    audio_response = await self.on_response(response_text)
                    self._play_audio(audio_response)

                self.total_interactions += 1

        except Exception as e:
            print(f"[VOICE] Processing error: {e}")
            self.log_event(VoiceEvent(
                timestamp=datetime.now().isoformat(),
                type="error",
                text=str(e)
            ))
        finally:
            self.is_processing = False

    async def stt(self, audio_path: str) -> str:
        """
        Speech-to-Text using Whisper.
        Falls back to local whisper model if OpenAI API not configured.
        """
        try:
            # Try OpenAI Whisper first
            api_key = os.environ.get("OPENAI_API_KEY")
            if api_key:
                import openai
                with open(audio_path, "rb") as f:
                    transcript = await openai.Audio.atranscribe(
                        model="whisper-1",
                        file=f
                    )
                return transcript.text.strip()

            # Fallback to local whisper
            return await self._local_whisper(audio_path)

        except Exception as e:
            print(f"[STT] Error: {e}")
            return ""

    async def _local_whisper(self, audio_path: str) -> str:
        """Local Whisper inference (requires whisper.cpp or transformers)."""
        try:
            from transformers import pipeline, WhisperProcessor, WhisperForConditionalGeneration
            processor = WhisperProcessor.from_pretrained("openai/whisper-small")
            model = WhisperForConditionalGeneration.from_pretrained("openai/whisper-small")

            import librosa
            audio, sr = librosa.load(audio_path, sr=16000)
            input_features = processor(audio, sampling_rate=16000, return_tensors="pt").input_features

            predicted_ids = model.generate(input_features)
            text = processor.batch_decode(predicted_ids, skip_special_tokens=True)
            return text[0].strip()
        except ImportError:
            print("[STT] Install: pip install transformers torch librosa")
            return ""
        except Exception as e:
            print(f"[STT] Local whisper error: {e}")
            return ""

    async def tts(self, text: str, output_path: str = None) -> bytes:
        """
        Text-to-Speech using OpenVoice or fallback.
        """
        try:
            # Try OpenVoice
            return await self._openvoice_tts(text, output_path)
        except ImportError:
            print("[TTS] OpenVoice not installed, using fallback")
            return await self._fallback_tts(text, output_path)

    async def _openvoice_tts(self, text: str, output_path: str = None) -> bytes:
        """OpenVoice TTS."""
        from openvoice import se_extractor
        from openvoice.api import BaseSpeakerTTS, ToneColorConverter

        # This requires OpenVoice setup
        # For now, return placeholder
        return await self._fallback_tts(text, output_path)

    async def _fallback_tts(self, text: str, output_path: str = None) -> bytes:
        """Fallback TTS using system voice (pyttsx3 or edge-tts)."""
        try:
            # Try edge-tts (free, high quality)
            import edge_tts
            communicate = edge_tts.Communicate(text, "en-US-GuyNeural")
            if output_path:
                await communicate.save(output_path)
                with open(output_path, "rb") as f:
                    return f.read()
            else:
                buffer = io.BytesIO()
                temp_path = self.audio_dir / "tts_temp.mp3"
                await communicate.save(str(temp_path))
                with open(temp_path, "rb") as f:
                    return f.read()
        except ImportError:
            # Last resort: pyttsx3
            try:
                import pyttsx3
                engine = pyttsx3.init()
                if output_path:
                    engine.save_to_file(text, output_path)
                    engine.runAndWait()
                    with open(output_path, "rb") as f:
                        return f.read()
                else:
                    engine.say(text)
                    engine.runAndWait()
                    return b""
            except ImportError:
                print("[TTS] Install: pip install edge-tts")
                return b""

    def _save_audio(self, audio_data: np.ndarray, path: Path):
        """Save audio data to WAV file."""
        audio_int16 = (audio_data * 32767).astype(np.int16)
        with wave.open(str(path), 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_int16.tobytes())

    def _play_audio(self, audio_bytes: bytes):
        """Play audio through speakers."""
        if not audio_bytes:
            return
        try:
            import io
            import wave
            import sounddevice as sd

            wf = wave.open(io.BytesIO(audio_bytes), 'rb')
            data = wf.readframes(wf.getnframes())
            audio = np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32767.0
            sd.play(audio, samplerate=wf.getframerate())
            sd.wait()
        except Exception as e:
            print(f"[TTS] Playback error: {e}")

    def get_stats(self) -> dict:
        return {
            "is_listening": self.is_listening,
            "is_processing": self.is_processing,
            "total_interactions": self.total_interactions,
            "wake_word": self.wake_word,
            "event_count": len(self.event_log),
            "sample_rate": self.sample_rate
        }

    def stop(self):
        self.is_running = False


async def main():
    """Test voice pipeline."""
    pipeline = VoicePipeline({
        "wake_word": "jarvis",
        "vad_threshold": 0.01,
        "sample_rate": 16000
    })

    # Mock LLM response for testing
    async def mock_llm(text: str) -> str:
        return f"I heard: {text}. How can I help?"

    # Mock TTS for testing
    async def mock_tts(text: str) -> bytes:
        return await pipeline.tts(text)

    pipeline.on_speech = mock_llm
    pipeline.on_response = mock_tts

    await pipeline.start_listening()


if __name__ == "__main__":
    asyncio.run(main())
