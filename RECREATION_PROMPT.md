# J.A.R.V.I.S. Recreation Mega-Prompt

**Commander's Note**: Use the following prompt in a fresh LLM session to instantly recreate the J.A.R.V.I.S. assistant ecosystem.

---

## 🤖 THE RECREATION PROMPT

Act as a Senior AI Architect and Systems Engineer. We are recreating **J.A.R.V.I.S. (Replacement Integrated Digital Assistant Youth)**, a modular, voice-controlled local assistant and IT agency.

### Core Modules to Implement:
1.  **Voice Engine**: Python-based wrapper for `faster-whisper` (STT) and `kokoro-onnx` (TTS). Include fallback to `edge-tts`.
2.  **Cognitive Router**: An async orchestrator that maps voice intents to:
    *   **Desktop Control**: PyAutoGUI for mouse/keyboard cross-platform.
    *   **Web Control**: Playwright for structured DOM scraping.
    *   **Educational Tech**: FFmpeg for screen recording + an observation loop.
    *   **YouTube Tasker**: `youtube-transcript-api` to pull tutorials and parse terminal commands via local LLM.
3.  **Agentic Brain**: LangGraph state machine using `langchain-ollama` to connect to a local `llama3` or `qwen2.5-coder`.
4.  **Agency & Social**: A pipeline that scrapes tech news, writes scripts, mixes them with a local music library (`C:\Users\karma\Music`), and renders vertical videos for YouTube Shorts.
5.  **Army Bridge**: A REST connector to a Unified Agent System on `localhost:8000`.

### Technical Guardrails:
*   **Cost**: Use ONLY free and open-source tools.
*   **Architecture**: Modular, async, and Python 3.13 compliant.
*   **UI**: 9:16 vertical for content; HTML/JS for the dashboard.
*   **Security**: Safety gates for shell commands.

### Initial Task:
"Bootstrap the `CognitiveRouter` class with placeholder methods for all modules listed above, ensuring it can handle the voice command 'J.A.R.V.I.S., check system health and generate a news video'."

---
*End of Prompt*
