# 🧠 JARVIS Unified AI System

**Just A Rather Very Intelligent System**

The complete integration of KARMA OS Dashboard, AI CLI Manager, and specialized AI agents into one unified control center.

---

## 🚀 Quick Start

### Option 1: Run Server + Dashboard

```powershell
# Start JARVIS Backend
cd C:\Users\karma\JARVIS
python jarvis_server.py

# Then open in browser:
jarvis_dashboard.html
```

### Option 2: Use Startup Script

```powershell
# Double-click or run:
.\START-JARVIS.bat
```

---

## 📋 Components

| Component | Description | Port |
|-----------|-------------|------|
| **JARVIS Server** | Unified backend API | 9000 |
| **Control Dashboard** | Web-based UI | Static |
| **AI Agents** | Coding, Research, Trading | - |
| **CLI Manager** | AI tool management | Integrated |
| **Voice AI** | OpenRouter integration | - |

---

## 🤖 AI Agents

### JARVIS Main (Orchestrator)
Coordinates all other agents and handles general tasks.

### Coding Agent 💻
- Code generation
- Code review
- Bug fixing
- Test generation
- Refactoring

### Research Agent 🔬
- Web search
- Information synthesis
- Summarization
- Competitive analysis
- Literature review

### Trading Agent 📈
- Crypto price monitoring
- Technical analysis
- Market sentiment
- Alert generation
- Portfolio tracking

---

## 🎯 Features

### Unified Dashboard
- Real-time system metrics (CPU, RAM, Disk, Network)
- Agent status and control
- CLI tool management
- Live notifications
- Voice control interface

### Agent Capabilities
- Execute tasks via API or dashboard
- Multi-agent research pipelines
- Code generation and review
- Trading analysis and alerts

### CLI Tool Management
- Start/stop AI tools with memory profiles
- Monitor resource usage
- Automatic process detection
- Memory optimization

### Voice Control
- Speech-to-text input
- Text-to-speech responses
- Local command execution
- Natural language interface

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file or set system variables:

```bash
# API Keys
OPENROUTER_API_KEY=your_key_here
GITHUB_TOKEN=your_token_here

# Server Config
JARVIS_PORT=9000
JARVIS_DEBUG=false
```

### Required Dependencies

```powershell
# Install Python packages
pip install psutil langchain langchain-openai duckduckgo-search wikipedia

# Optional: For additional features
pip install coingecko-python requests
```

---

## 📡 API Endpoints

### System

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/stream` | GET | SSE telemetry stream |
| `/api/metrics` | GET | System metrics |
| `/api/config` | GET | Configuration |
| `/api/notifications` | GET | Recent notifications |

### Agents

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/agents` | GET | List all agents |
| `/api/agent/execute` | POST | Execute agent task |
| `/api/agent/research` | POST | Multi-agent research |

### CLI Tools

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/cli/status` | GET | CLI tools status |
| `/api/cli/tools` | GET | Available tools |
| `/api/cli/profiles` | GET | Memory profiles |
| `/api/cli/start` | POST | Start a tool |
| `/api/cli/stop` | POST | Stop a tool |
| `/api/cli/stop-all` | POST | Stop all tools |

### Voice AI

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/voice` | POST | Voice AI conversation |
| `/api/voice/clear` | POST | Clear session history |

---

## 💻 Usage Examples

### Start a CLI Tool

```bash
curl -X POST http://localhost:9000/api/cli/start \
  -H "Content-Type: application/json" \
  -d '{"tool": "opencode", "profile": "balanced"}'
```

### Execute Agent Task

```bash
curl -X POST http://localhost:9000/api/agent/execute \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "coding_agent", "task": "Write a Python function to sort a list"}'
```

### Research Topic

```bash
curl -X POST http://localhost:9000/api/agent/research \
  -H "Content-Type: application/json" \
  -d '{"topic": "Latest developments in AI agents"}'
```

### Voice Conversation

```bash
curl -X POST http://localhost:9000/api/voice \
  -H "Content-Type: application/json" \
  -d '{"text": "What is the weather today?", "session_id": "default"}'
```

---

## 🎨 Dashboard Features

### Real-time Metrics
- CPU, Memory, Disk usage gauges
- Network activity monitoring
- System uptime tracker

### Agent Management
- View all active agents
- Execute tasks directly
- Monitor agent status

### CLI Tool Control
- Start/stop tools with one click
- Memory profile selection
- Running process monitoring

### Voice Panel
- Type or speak commands
- Get spoken responses
- Full hands-free operation

---

## 🛠️ Troubleshooting

### Server Won't Start
```powershell
# Check if port is in use
netstat -ano | findstr :9000

# Run with debug mode
$env:JARVIS_DEBUG="true"
python jarvis_server.py
```

### Agents Not Available
```powershell
# Check API key
echo $env:OPENROUTER_API_KEY

# Test LangChain installation
python -c "import langchain; print('OK')"
```

### Voice Not Working
- Use Chrome or Edge for best speech recognition support
- Allow microphone permissions
- Check that `window.SpeechRecognition` is available

---

## 📁 File Structure

```
JARVIS/
├── jarvis_server.py          # Main backend server
├── jarvis_dashboard.html     # Control center UI
├── specialized_agents.py     # Coding, Research, Trading agents
├── START-JARVIS.bat          # Quick start script
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

---

## 🔗 Integration with Existing Systems

### KARMA OS Dashboard
The JARVIS server can run alongside the existing KARMA OS telemetry server (port 8888). Both can be accessed from the same interface.

### AI CLI Manager
JARVIS includes all CLI Manager functionality. You can migrate from the standalone CLI Manager (port 3000) to JARVIS.

### OpenClaw Agents
JARVIS can coordinate with OpenClaw agents. Configure the gateway URL in the server config.

---

## 🚀 Advanced Features

### Multi-Agent Pipelines
Chain multiple agents for complex tasks:
1. Research Agent gathers information
2. Coding Agent implements solution
3. Review Agent validates quality

### Automated Alerts
Set up trading alerts that notify you when prices hit targets.

### Custom Agent Creation
Extend `specialized_agents.py` to create domain-specific agents.

---

## 📊 Performance

### Memory Profiles

| Profile | RAM | Use Case |
|---------|-----|----------|
| Light | 4 GB | Run 5-6 tools |
| Balanced | 6 GB | Run 3-4 tools |
| Heavy | 8 GB | Run 2-3 tools |
| Single | 12 GB | Max performance |
| Ultra | 16 GB | 32GB+ systems |

---

## 🎯 Next Steps

1. **Configure API Keys** - Set up OpenRouter for AI agents
2. **Start Server** - Run `START-JARVIS.bat`
3. **Open Dashboard** - Navigate to `jarvis_dashboard.html`
4. **Test Agents** - Try executing a simple task
5. **Set Up Voice** - Allow microphone and test voice commands

---

## 📝 License

MIT License - Use freely for personal and commercial projects.

---

**JARVIS is your complete AI command center. Welcome to the future of human-AI collaboration.** 🚀
