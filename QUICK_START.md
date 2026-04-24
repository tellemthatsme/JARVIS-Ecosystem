# 🚀 JARVIS Quick Start Guide

**Your API Keys Are Configured and Ready!** ✅

---

## ✅ What's Working

- **OpenRouter API:** ✅ Configured and tested
- **OpenAI API:** ⚠️ Rate limited (fallback only)
- **JARVIS Server:** ✅ Running on port 9000
- **Dashboard:** ✅ Opened in browser

---

## 🎯 Try These Voice Commands

Click the **microphone icon** in the dashboard and say:

### System Control
- "Start opencode"
- "Start claude"
- "Stop all tools"
- "System status"
- "Memory usage"

### Agent Tasks
- "Ask agent to write a hello world function"
- "Research quantum computing"
- "Code a calculator app"

### Information
- "Bitcoin price"
- "Ethereum price"
- "What time is it"
- "What's the date"

---

## 🎮 Dashboard Features

### Tabs
1. **Dashboard** - System metrics, logs
2. **Agents** - Execute AI tasks
3. **CLI Tools** - Manage AI tools
4. **Widgets** - Weather, News, Calendar, GitHub
5. **Settings** - Configuration

### Drag & Drop
- Grab panels by the **grip icon** (⋮⋮)
- Drag to reorder layout
- Layout auto-saves

### Voice Panel
- Click **mic icon** in header
- Type or speak commands
- Get spoken responses

---

## 📡 API Endpoints

Test in browser or curl:

```bash
# Health check (see API key status)
curl http://localhost:9000/health

# System metrics
curl http://localhost:9000/api/metrics

# List agents
curl http://localhost:9000/api/agents

# CLI tools status
curl http://localhost:9000/api/cli/status

# Widgets data
curl http://localhost:9000/api/widgets
```

---

## 🔧 Managing AI Tools

### Start a Tool
```bash
curl -X POST http://localhost:9000/api/cli/start \
  -H "Content-Type: application/json" \
  -d '{"tool": "opencode", "profile": "balanced"}'
```

### Stop a Tool
```bash
curl -X POST http://localhost:9000/api/cli/stop \
  -H "Content-Type: application/json" \
  -d '{"tool": "opencode"}'
```

### Stop All
```bash
curl -X POST http://localhost:9000/api/cli/stop-all
```

---

## 🤖 Execute Agent Tasks

### Via Dashboard
1. Go to **Agents** tab
2. Select task type
3. Enter your task
4. Click **Execute Task**

### Via API
```bash
curl -X POST http://localhost:9000/api/agent/execute \
  -H "Content-Type: application/json" \
  -d '{"agent_id": "jarvis_main", "task": "Write a Python function"}'
```

### Research Topic
```bash
curl -X POST http://localhost:9000/api/agent/research \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI agents in 2026"}'
```

---

## 🎨 Customization

### Change Theme
Edit `jarvis_dashboard.html`:
```javascript
const savedTheme = localStorage.getItem('os_theme') || 'cyberpunk';
// Change to: 'stealth', 'alert', or custom
```

### Add Widgets
See `jarvis_server.py` → `WidgetManager` class
Add your own widget endpoints.

### Configure Agents
Edit `specialized_agents.py` to customize agent behavior.

---

## 🐛 Troubleshooting

### Server Not Starting?
```powershell
cd C:\Users\karma\JARVIS
python jarvis_server.py
```

### Dashboard Not Loading?
- Check server is running: http://localhost:9000/health
- Clear browser cache (Ctrl+Shift+R)
- Check browser console (F12)

### Voice Not Working?
- Use Chrome or Edge browser
- Allow microphone permissions
- Check `window.SpeechRecognition` support

### API Keys Not Loading?
- Verify `.env` file at: `C:\Users\karma\.env`
- Restart server after editing `.env`
- Run test: `python test_api_keys.py`

---

## 📊 System Status

Check these URLs:
- **Health:** http://localhost:9000/health
- **Metrics:** http://localhost:9000/api/metrics
- **Agents:** http://localhost:9000/api/agents
- **CLI Status:** http://localhost:9000/api/cli/status
- **Widgets:** http://localhost:9000/api/widgets

---

## 🎯 Next Steps

1. ✅ **Explore Dashboard** - Click around, try tabs
2. ✅ **Test Voice** - Click mic, say "system status"
3. ✅ **Start a Tool** - Try "start opencode"
4. ✅ **Execute Agent** - Go to Agents tab, run a task
5. ✅ **Check Widgets** - Widgets tab, refresh data

---

## 📚 Full Documentation

- **README.md** - Complete guide
- **DOCUMENTATION_INDEX.md** - All docs
- **ENHANCEMENTS_ROADMAP.md** - Future features
- **BUILD_SUMMARY.md** - What was built

---

## 🆘 Getting Help

1. Check documentation in `JARVIS/` folder
2. Run `python test_api_keys.py` to verify setup
3. Check server logs for errors
4. Review `ENHANCEMENTS_ROADMAP.md` for known issues

---

**JARVIS is ready! Have fun exploring!** 🎉

**Server:** http://localhost:9000  
**Dashboard:** http://localhost:9000  
**SSE Stream:** http://localhost:9000/stream
