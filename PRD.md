# Product Requirements Document: J.A.R.V.I.S.

## 1. Vision & Mission
J.A.R.V.I.S. (Replacement Integrated Digital Assistant Youth) is a 100% free, local, voice-controlled personal assistant and IT agency. It empowers the Commander to control their environment, develop software, manage social media, and learn new technical skills through a seamless voice interface and an army of autonomous AI agents.

## 2. Core Features
### 2.1 Voice Interface (The Ears & Mouth)
- **Local STT**: High-accuracy, offline speech-to-text via Faster-Whisper.
- **Local/Free TTS**: Blazing-fast neural voice via Kokoro ONNX and Edge-TTS fallback.
- **Voice Activity Detection**: Intelligent listening using Silero VAD.

### 2.2 Cognitive Brain (The Mind)
- **Local Models**: Integration with Ollama running Llama 3, Qwen 2.5, and Hermes.
- **Agentic Logic**: Multi-step reasoning and self-correction using LangGraph.
- **Cognitive Router**: Semantic intent matching to route commands to specialized modules.

### 2.3 Desktop & Web Hands (The Body)
- **OS Control**: Cross-platform mouse and keyboard automation via PyAutoGUI.
- **Web Browsing**: Fast, DOM-based browser automation via Playwright.
- **Screen Observation**: Real-time screen snapshots for visual context and monitoring.

### 2.4 Educational Tech (The Teacher)
- **Teaching Mode**: Automated screen recording via FFmpeg combined with real-time vocal guidance.
- **Learning from Web**: Extracting and executing technical tasks directly from YouTube transcripts.

### 2.5 Agency & Social (The Business)
- **Autonomous Coding**: Delegation to OpenHands and MetaGPT for full-scale app builds.
- **Social Media Management**: Automated daily news scraping and video generation (mixed with local music library).
- **Foot Clan Integration**: Direct link to a Unified Agent System for enterprise SaaS operations.

## 3. User Personas
- **The Commander**: The primary user who interacts via voice to delegate tasks and manage projects.
- **The Apprentice**: A version of J.A.R.V.I.S. focused on teaching the Commander new skills.
- **The Agent Army**: Specialized sub-agents (Agent Zero, Hermes, etc.) who execute heavy technical lifting.

## 4. Technical Requirements
- **Hardware**: Windows/Mac/Linux PC with Microphone and Speaker.
- **Software**: Python 3.13, Node.js, FFmpeg, Ollama.
- **Cost**: $0 (Prioritizing open-source and free tiers).

## 5. Security & Privacy
- **Offline First**: Voice processing and reasoning happen locally whenever possible.
- **Safety Gate**: Verbal confirmation required for sensitive shell commands.
