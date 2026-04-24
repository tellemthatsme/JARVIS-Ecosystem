# J.A.R.V.I.S. Developer Documentation

## 1. System Architecture
J.A.R.V.I.S. is built on a modular Python-based architecture designed for low-latency voice interaction and multi-agent coordination.

### 1.1 Core Modules
- **`main.py`**: The entry point that initializes the Pipecat pipeline.
- **`cognitive_router.py`**: Orchestrates intent mapping and routes tasks to specialized modules.
- **`voice_ai.py`**: Wraps Faster-Whisper and Kokoro-ONNX for audio I/O.
- **`langgraph_agent.py`**: Implements state-aware reasoning loops using local LLMs.
- **`desktop_agent.py`**: Handles OS-level automation and FFmpeg recording.
- **`youtube_agent.py`**: Ingests transcripts for learning and task extraction.
- **`content_pipeline.py`**: Automated content creation system.
- **`foot_clan_bridge.py`**: REST interface to the Unified Agent System.

## 2. Technology Stack
- **Framework**: Pipecat (Low-latency Audio Pipeline)
- **Local Brain**: Ollama (Llama 3, Qwen 2.5 Coder)
- **Agentic Logic**: LangGraph / LangChain
- **Vision/GUI**: PyAutoGUI, OpenCV, PIL
- **Web**: Playwright (Headless/Headful)
- **Audio**: Sounddevice, Soundfile, Edge-TTS
- **Tools**: FFmpeg, Netdata API, Ansible

## 3. Data Flow
1. **User Speaks** -> Silero VAD triggers STT.
2. **STT (Whisper)** -> Converts audio to text.
3. **Cognitive Router** -> Analyzes text; if a keyword is found, routes to module.
4. **Agent Logic (LangGraph)** -> If complex, loops between LLM and tools.
5. **Action** -> Desktop move, Web scrape, or Agency task.
6. **Feedback** -> TTS (Kokoro/Edge) confirms action to user.

## 4. Setup for Developers
1. Clone the repo.
2. Install dependencies: `pip install -r requirements.txt`.
3. Install FFmpeg and add to PATH.
4. Run `ollama serve` and pull required models.
5. Execute `python main.py` to start the assistant.

## 5. Security Protocols
- **Command Sanitization**: All shell commands are logged and checked for dangerous patterns.
- **Vocal Approval**: High-severity actions require a "Go ahead" or "Yes" from the Commander.
