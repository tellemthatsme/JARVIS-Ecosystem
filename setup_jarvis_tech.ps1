# Setup script for J.A.R.V.I.S. Core Technologies
# Run this script in a PowerShell terminal as Administrator if possible.

Write-Output "Starting J.A.R.V.I.S. Technology Stack Setup..."

# 1. Voice AI (STT / TTS)
Write-Output "Installing Next-Gen Voice AI (Faster-Whisper, Kokoro-ONNX)..."
pip install faster-whisper soundfile sounddevice numpy
pip install kokoro-onnx  # Fast, local TTS

# 2. Agent Orchestration (MetaGPT, Composio)
Write-Output "Installing Agent Orchestration Tools (MetaGPT, Composio MCP)..."
pip install metagpt
pip install composio-core composio-openai

# 3. Desktop & Browser Control
Write-Output "Installing Desktop & Browser Control (Playwright, PyAutoGUI, OpenCV)..."
pip install playwright pyautogui opencv-python pillow
playwright install chromium

# 4. Sysadmin & IT Operations
Write-Output "Installing Sysadmin dependencies..."
pip install paramiko  # Often used for python-based SSH/sysadmin
# Note: Ansible is typically run via WSL or native Linux, but we'll install python bindings.
pip install psutil cpuinfo

Write-Output "J.A.R.V.I.S. Setup Complete. Ready to initialize the Foot Clan."
