# J.A.R.V.I.S. User Guide

## Introduction
J.A.R.V.I.S. is your local, voice-controlled AI technician and developer agency. It is designed to run on your PC with zero cloud costs by leveraging optimized local models.

## Getting Started
1. **Booting**: Run `python main.py` from the `jarvis/` directory.
2. **Wake Word**: Simply speak your command. J.A.R.V.I.S. uses Silero VAD to detect when you are talking.
3. **Responses**: J.A.R.V.I.S. will respond through your speakers using the Kokoro neural voice.

## Common Voice Commands

### 🖥️ Desktop & IT
- *"J.A.R.V.I.S., check system health."* -> Reports CPU and RAM usage.
- *"J.A.R.V.I.S., are there any Netdata alerts?"* -> Checks local monitoring servers.
- *"J.A.R.V.I.S., open the browser and research [Topic]."* -> Triggers a Playwright automation.
- *"J.A.R.V.I.S., teach me how to use Python."* -> Starts a screen recording and provides voice guidance.

### 🎥 YouTube Automation
- *"J.A.R.V.I.S., watch this video and do the task: [URL]"* -> Downloads the video transcript, extracts actionable steps (like terminal commands), and executes them automatically.
- *"J.A.R.V.I.S., look at this youtube tutorial [URL]"* -> Scans for setup instructions and performs the configuration for you.

### 💻 Development & Agency
- *"J.A.R.V.I.S., start a software company to build a new dashboard."* -> Invokes MetaGPT to design and code a full project.
- *"J.A.R.V.I.S., audit my repository on GitHub."* -> Triggers the OpenClaw repo commander.
- *"J.A.R.V.I.S., code a new login page."* -> Delegates the task to OpenHands (OpenDevin).

### 🚀 The Foot Clan (Unified Agent System)
- *"J.A.R.V.I.S., deploy this project to Vercel."* -> Connects to the Foot Clan backend to handle the cloud deployment.
- *"J.A.R.V.I.S., create a Linear task for [Task Name]."* -> Synchronizes your project management with the Linear API.

## Teaching Mode
When you say *"J.A.R.V.I.S., teach me [Topic]"*, the assistant:
1. Starts an FFmpeg screen recording.
2. Takes periodic screenshots to observe your actions.
3. Provides step-by-step vocal advice if you get stuck.
4. Stops recording when you say *"J.A.R.V.I.S., stop teaching."*

## Troubleshooting
- **No Response**: Check if Ollama is running (`ollama serve`).
- **Audio Lag**: Ensure you are using the `tiny.en` Whisper model for lower latency.
- **Permission Errors**: Run the terminal as Administrator for PyAutoGUI desktop control.
