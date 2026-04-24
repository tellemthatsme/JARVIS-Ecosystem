import asyncio
import base64
import pyautogui
import time
import subprocess
import os
from io import BytesIO
from PIL import Image
from loguru import logger

class JarvisTeachingMode:
    """
    Handles the 'Teaching Mode' where J.A.R.V.I.S. records the screen,
    observes user actions, and provides vocal guidance.
    """
    def __init__(self, voice_engine, output_dir="jarvis/recordings"):
        self.voice_engine = voice_engine
        self.output_dir = output_dir
        self.is_teaching = False
        self.recording_process = None
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    async def start_teaching(self, topic):
        """Activates recording and observation."""
        if self.is_teaching:
            return "I am already in teaching mode, Commander."
            
        self.is_teaching = True
        logger.info(f"Starting Teaching Mode: {topic}")
        
        # 1. Start Screen Recording (FFmpeg)
        timestamp = time.strftime("%Y%m%d-%H%M%S")
        output_file = os.path.join(self.output_dir, f"tutorial_{timestamp}.mp4")
        
        # Command for Windows gdigrab. Adjust for Mac (avfoundation) or Linux (x11grab)
        # Using a low framerate to save resources
        ffmpeg_cmd = [
            "ffmpeg", "-y", "-f", "gdigrab", "-framerate", "15", 
            "-i", "desktop", "-c:v", "libx264", "-pix_fmt", "yuv420p", output_file
        ]
        
        try:
            # Run in background
            self.recording_process = subprocess.Popen(ffmpeg_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logger.success(f"Recording started: {output_file}")
        except Exception as e:
            logger.error(f"Failed to start FFmpeg: {e}")

        # 2. Vocal Confirmation
        await self.voice_engine.speak_text(f"Teaching mode activated. I am now recording and monitoring your progress on {topic}.")

        # 3. Start Observation Loop
        asyncio.create_task(self.observation_loop())
        return "Teaching mode online."

    async def stop_teaching(self):
        """Deactivates recording and observation."""
        if not self.is_teaching:
            return "Teaching mode is not active."
            
        self.is_teaching = False
        logger.info("Stopping Teaching Mode.")
        
        if self.recording_process:
            self.recording_process.terminate()
            logger.success("Recording saved.")
            
        await self.voice_engine.speak_text("Teaching mode deactivated. The recording has been saved to your recordings folder.")
        return "Teaching mode offline."

    async def observation_loop(self):
        """Periodically captures the screen and provides feedback."""
        logger.info("Observation loop started.")
        step = 0
        while self.is_teaching:
            # Capture and analyze every 10 seconds
            await asyncio.sleep(10)
            if not self.is_teaching: break
            
            step += 1
            logger.info(f"Observing user action (Step {step})...")
            
            # 1. Capture Screen
            screenshot = pyautogui.screenshot()
            screenshot = screenshot.resize((640, 360), Image.LANCZOS) # Small for fast analysis
            
            # 2. Vision Analysis (MOCKED)
            # In production, send 'screenshot' to Ollama (Llava) or Gemini Flash
            # feedback = await self.analyze_screen(screenshot)
            
            # Mock feedback every 30 seconds
            if step % 3 == 0:
                feedback = "I noticed you are working in the terminal. Remember to verify your python environment before proceeding."
                await self.voice_engine.speak_text(feedback)
                logger.info(f"Vocal Guidance: {feedback}")

    async def analyze_screen(self, image):
        """Integration point for local or cloud vision models."""
        # Placeholder for VLM API call
        return "Analyzing current screen state..."

if __name__ == "__main__":
    # Scaffolding for local test
    from .voice_ai import JarvisVoiceEngine
    engine = JarvisVoiceEngine()
    teacher = JarvisTeachingMode(engine)
    # asyncio.run(teacher.start_teaching("Python Programming"))
