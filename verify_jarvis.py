import os
import sys
import subprocess
import requests
from loguru import logger

def verify_tech_stack():
    logger.info("=== J.A.R.V.I.S. System Verification ===")
    
    # 1. Check Python Dependencies
    modules = ["faster_whisper", "kokoro_onnx", "pyautogui", "playwright", "metagpt", "composio", "psutil"]
    for mod in modules:
        try:
            __import__(mod)
            logger.success(f"Module '{mod}' is installed.")
        except ImportError:
            logger.error(f"Module '{mod}' is MISSING.")

    # 2. Check Ollama (The Brain)
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            logger.success("Ollama is running locally.")
            models = [m['name'] for m in response.json().get('models', [])]
            logger.info(f"Available local models: {models}")
        else:
            logger.warning("Ollama is reachable but returned an error.")
    except Exception:
        logger.error("Ollama is NOT running. (Run 'ollama serve')")

    # 3. Check FFmpeg (The Editor)
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        logger.success("FFmpeg is installed and accessible.")
    except Exception:
        logger.error("FFmpeg is MISSING from PATH.")

    # 4. Check Music Directory (The Soundtrack)
    music_dir = r"C:\Users\karma\Music"
    if os.path.exists(music_dir):
        files = [f for f in os.listdir(music_dir) if f.endswith(('.mp3', '.wav'))]
        logger.success(f"Music directory found. Detected {len(files)} audio tracks.")
    else:
        logger.warning(f"Music directory NOT FOUND at {music_dir}")

    # 5. Check Foot Clan Backend (The Army)
    try:
        response = requests.get("http://localhost:8000/docs", timeout=2)
        if response.status_code == 200:
            logger.success("Foot Clan (Unified Agent System) backend is ONLINE.")
        else:
            logger.warning("Foot Clan backend is reachable but returned status {response.status_code}.")
    except Exception:
        logger.info("Foot Clan backend is currently OFFLINE (Typical for local dev).")

    logger.info("=== Verification Complete ===")

if __name__ == "__main__":
    verify_tech_stack()
