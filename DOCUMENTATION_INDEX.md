# J.A.R.V.I.S. Master Documentation Index

Welcome, Commander. This document serves as the central hub for the J.A.R.V.I.S. (Replacement Integrated Digital Assistant Youth) Personal Assistant and IT Agency system.

## 📁 System Modules
- **Voice Engine** (`voice_ai.py`): Local Faster-Whisper STT and Kokoro ONNX TTS. Completely offline and free.
- **Cognitive Router** (`cognitive_router.py`): The main brain that parses intents and delegates to sub-agents.
- **Desktop Controller** (`desktop_agent.py`): PyAutoGUI mouse/keyboard control and FFmpeg screen recording.
- **Agency Orchestrator** (`agent_orchestrator.py`): Integrates MetaGPT, OpenHands, and OpenClaw.
- **Sysadmin Module** (`sysadmin.py`): System health, Netdata alerts, and Ansible automation.
- **Foot Clan Bridge** (`foot_clan_bridge.py`): Interface to the Unified Agent System (UAS) backend.

## 🛠️ Setup & Installation
- **Initialization**: Run `setup_jarvis_tech.ps1` in PowerShell (Administrator) to install all Python dependencies.
- **Models**: Ensure `kokoro-v0_19.onnx` and `voices.bin` are placed in the `jarvis/models/` directory for offline speech.
- **Hardware**: Requires a working Microphone and Speakers/Headphones for the voice loop.

## 📖 Operational Guides
1. [User Guide](./USER_GUIDE.md): How to interact with J.A.R.V.I.S. via voice.
2. [Technical Specification](./TECHNICAL_SPEC.md): Deep dive into the architecture and agent integrations.
3. [Voice Command Reference](./VOICE_COMMANDS.md): List of supported voice intents.

## 🚀 Agency Features
- **MetaGPT**: Say "J.A.R.V.I.S., create a software company for [Idea]" to start a multi-agent development cycle.
- **OpenClaw**: Say "J.A.R.V.I.S., audit this repository [URL]" to trigger a deep security and quality audit.
- **Foot Clan**: Integrated with your existing AI Army for enterprise-grade SaaS deployments.

---
*Status: Alpha v1.0 (Treasure Hunter Mode)*
*Current Phase: Phase 1 Completion*
