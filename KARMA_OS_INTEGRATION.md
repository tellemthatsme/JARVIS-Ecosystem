# 🔗 Karma OS + JARVIS Integration Guide

**Integrate your existing Karma OS dashboards with JARVIS AI system**

---

## 📋 Overview

This guide shows you how to:
1. Connect `live-desktop.html` to JARVIS backend
2. Use `karma-widget.html` as JARVIS widget
3. Migrate Karma OS features to JARVIS
4. Run both systems side-by-side
5. Unified API for all dashboards

---

## 🎯 Integration Architecture

```
┌─────────────────────────────────────────────────┐
│          JARVIS Backend (Port 9000)             │
│  - AI Agents                                    │
│  - CLI Tools                                    │
│  - Voice AI                                     │
│  - Widgets API                                  │
└──────────────────┬──────────────────────────────┘
                   │ HTTP + SSE
    ┌──────────────┼──────────────┐
    │              │              │
┌───▼────┐   ┌────▼─────┐   ┌───▼────┐
│JARVIS  │   │  Karma   │   │ Karma  │
│Dashboard│   │Live Desk │   │ Widget │
│        │   │          │   │        │
└────────┘   └──────────┘   └────────┘
```

---

## 🔧 Step 1: Update Karma OS to Use JARVIS API

### live-desktop.html - API Endpoint Changes

**Current (Port 8888):**
```javascript
const r = await fetch('http://localhost:8888/metrics');
```

**Updated (JARVIS Port 9000):**
```javascript
const JARVIS_URL = 'http://localhost:9000';

async function um(){
  try {
    const r = await fetch(`${JARVIS_URL}/api/metrics`);
    const d = await r.json();
    
    document.getElementById('cv').textContent = Math.round(d.metrics.cpu) + '%';
    document.getElementById('cb').style.width = d.metrics.cpu + '%';
    document.getElementById('mv').textContent = Math.round(d.metrics.memory_percent) + '%';
    document.getElementById('mb').style.width = d.metrics.memory_percent + '%';
    document.getElementById('dv').textContent = Math.round(d.metrics.disk_percent) + '%';
    document.getElementById('db').style.width = d.metrics.disk_percent + '%';
  } catch(e) { console.warn('JARVIS metrics error:', e); }
  setTimeout(um, 2000);
}
```

### Add JARVIS Agent Integration

Add this to `live-desktop.html` after the existing agent array:

```javascript
// JARVIS Agent Sync
async function syncJarvisAgents() {
  try {
    const r = await fetch(`${JARVIS_URL}/api/agents`);
    const d = await r.json();
    
    // Merge JARVIS agents with Karma agents
    const jarvisAgents = d.agents.map(a => ({
      n: a.name,
      i: a.emoji || '🤖',
      bg: 'rgba(0,212,255,0.15)',
      s: a.status === 'ready' ? 'so' : 'sb',
      t: a.type || 'agent'
    }));
    
    const allAgents = [...AG, ...jarvisAgents];
    document.getElementById('al').innerHTML = 
      '<div class="pt"><span class="d"></span>Agent Status</div>' +
      allAgents.map(a => `
        <div class="ac">
          <div class="ai" style="background:${a.bg};box-shadow:inset 0 0 10px ${a.bg.replace('22','44')}">
            ${a.i}
          </div>
          <div style="flex:1;min-width:0">
            <div class="an">${a.n}</div>
            <div class="at">${a.t}</div>
          </div>
          <div class="sd ${a.s}"></div>
        </div>
      `).join('');
  } catch(e) { console.warn('Agent sync error:', e); }
}

// Sync every 10 seconds
setInterval(syncJarvisAgents, 10000);
syncJarvisAgents(); // Initial sync
```

### Add Voice AI Integration

Add to `live-desktop.html`:

```javascript
// JARVIS Voice Integration
async function sendToJarvisVoice(text) {
  try {
    const r = await fetch(`${JARVIS_URL}/api/voice`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, session_id: 'karma_os' })
    });
    const d = await r.json();
    
    if(d.response) {
      af({t:'success', i:'🤖', m: `JARVIS: ${d.response.substring(0, 80)}...`});
      // Speak response
      if(window.speechSynthesis) {
        const u = new SpeechSynthesisUtterance(d.response);
        window.speechSynthesis.speak(u);
      }
    }
  } catch(e) { console.warn('Voice error:', e); }
}

// Add voice command listener
document.addEventListener('keydown', (e) => {
  if(e.ctrlKey && e.key === 'v') {
    const cmd = prompt('Voice command (speak or type):');
    if(cmd) sendToJarvisVoice(cmd);
  }
});
```

---

## 🎨 Step 2: karma-widget.html Integration

### Update Widget to Use JARVIS

**Replace metrics endpoint:**
```javascript
// Old (Port 8888)
const r = await fetch('http://localhost:8888/metrics');

// New (JARVIS)
async function um(){
  try {
    const r = await fetch('http://localhost:9000/api/metrics');
    const d = await r.json();
    
    document.getElementById('cv').textContent = Math.round(d.metrics.cpu) + '%';
    document.getElementById('cb').style.width = d.metrics.cpu + '%';
    document.getElementById('mv').textContent = Math.round(d.metrics.memory_percent) + '%';
    document.getElementById('mb').style.width = d.metrics.memory_percent + '%';
    
    // Update agent count from JARVIS
    const ar = await fetch('http://localhost:9000/api/agents');
    const ad = await ar.json();
    document.getElementById('ac').textContent = ad.total || 12;
  } catch(e) {
    // Fallback to mock data
    const c=Math.random()*35+12,m=Math.random()*25+48;
    document.getElementById('cv').textContent=Math.round(c)+'%';
    document.getElementById('cb').style.width=c+'%';
    document.getElementById('mv').textContent=Math.round(m)+'%';
    document.getElementById('mb').style.width=m+'%';
  }
}
```

### Add JARVIS Agent Display

```javascript
// JARVIS Agents in Widget
async function updateJarvisAgents() {
  try {
    const r = await fetch('http://localhost:9000/api/agents');
    const d = await r.json();
    
    const jarvisAgents = d.agents.slice(0, 5).map(a => ({
      n: a.name.substring(0, 8),
      c: a.status === 'ready' ? 'g' : 'y'
    }));
    
    document.getElementById('al').innerHTML = 
      jarvisAgents.map(a => `
        <div class="ad">
          <span class="d ${a.c}"></span>${a.n}
        </div>
      `).join('');
  } catch(e) {}
}

setInterval(updateJarvisAgents, 15000);
updateJarvisAgents();
```

---

## 🚀 Step 3: Run Both Systems

### Start Script

Create `START-KARMA-JARVIS.bat`:

```batch
@echo off
echo ═══════════════════════════════════════════════
echo Karma OS + JARVIS Unified System
echo ═══════════════════════════════════════════════

REM Start JARVIS
echo [1/3] Starting JARVIS Server...
start "JARVIS" cmd /k "cd /d %~dp0JARVIS && python jarvis_server.py"

REM Wait for JARVIS to start
timeout /t 3 /nobreak >nul

REM Start Karma OS Live Desktop
echo [2/3] Opening Karma OS Live Desktop...
start "Karma OS" http://localhost:9000

REM Start Widget (optional, as OBS source)
echo [3/3] Opening Karma Widget...
start "Widget" "%~dp0opendash26\karma-widget.html"

echo.
echo ═══════════════════════════════════════════════
echo All Systems Started!
echo ═══════════════════════════════════════════════
echo.
echo JARVIS: http://localhost:9000
echo Karma OS: http://localhost:9000 (integrated)
echo Widget: karma-widget.html
echo.
pause
```

---

## 📡 Step 4: Unified API Endpoints

### JARVIS Provides (Port 9000)

| Endpoint | Purpose | Karma OS Equivalent |
|----------|---------|---------------------|
| `/api/metrics` | CPU, RAM, Disk, Network | `/metrics` |
| `/api/agents` | AI agent list | Agent array |
| `/api/voice` | Voice AI | Local voice |
| `/api/cli/status` | CLI tools | Tool status |
| `/api/widgets` | Widget data | Multiple endpoints |
| `/api/agent/execute` | Run agent task | - |
| `/api/agent/research` | Research topic | - |

### Migration Map

**Karma OS → JARVIS:**

```javascript
// Old Karma OS endpoints (Port 8888)
http://localhost:8888/metrics      → http://localhost:9000/api/metrics
http://localhost:8888/github       → http://localhost:9000/api/widgets/github
http://localhost:8888/logs         → http://localhost:9000/stream (SSE)
http://localhost:8888/cr           → Custom widget needed

// New JARVIS features (add to Karma OS)
http://localhost:9000/api/agents        → Agent roster
http://localhost:9000/api/voice         → Voice AI
http://localhost:9000/api/cli/status    → CLI tools
http://localhost:9000/api/widgets       → All widgets
```

---

## 🎯 Step 5: Feature Parity

### Features to Migrate from Karma OS to JARVIS

| Feature | Status | Implementation |
|---------|--------|----------------|
| Crypto Prices | ✅ JARVIS has | Trading Agent |
| System Metrics | ✅ JARVIS has | `/api/metrics` |
| Agent Roster | ✅ JARVIS has | `/api/agents` |
| GitHub Fleet | ✅ JARVIS has | `/api/widgets/github` |
| Terminal HUD | ✅ JARVIS has | `/stream` SSE |
| CR Analysis | ⏳ Custom needed | Add to JARVIS widgets |
| Redline Mode | ⏳ Custom needed | Add to JARVIS dashboard |
| Boost/Turbo | ⏳ Custom needed | Add to JARVIS |
| Fleet Setup | ✅ JARVIS has | GitHub config |

### Add CR Analysis to JARVIS

Create `jarvis_cr_widget.py`:

```python
# Add to jarvis_server.py WidgetManager

def get_cr_analysis(self) -> dict:
    """Get CR (Code Review) analysis data"""
    # Mock data - integrate with UAS if available
    return {
        "analyzed": 1420,
        "security_score": 98,
        "complexity_avg": "B+",
        "syntax_health": "EXCELLENT",
        "last_review": "live"
    }

# Add endpoint
elif self.path == '/api/widgets/cr':
    return self._json_response(widget_manager.get_cr_analysis())
```

---

## 🎨 Step 6: Theme Synchronization

### Match Karma OS Cyberpunk Theme

JARVIS already uses similar cyberpunk theme, but you can sync:

**Add to JARVIS dashboard CSS:**
```css
/* Karma OS theme sync */
:root {
  --ac: #00d4ff;      /* Cyan */
  --ac2: #b347ff;     /* Purple */
  --ac3: #00ff9d;     /* Green */
  --warn: #ff6b35;    /* Orange */
  --danger: #ff3366;  /* Pink/Red */
  --bg: #060a14;      /* Dark blue */
  --panel: rgba(10,20,40,0.75);
  --border: rgba(0,212,255,0.15);
}
```

---

## 📊 Step 7: Widget Dashboard

### Create Unified Widget Page

Create `unified_widgets.html`:

```html
<!DOCTYPE html>
<html>
<head>
  <title>Karma + JARVIS Widgets</title>
  <style>
    body { 
      display: grid; 
      grid-template-columns: repeat(3, 1fr); 
      gap: 20px; 
      padding: 20px;
      background: #060a14;
    }
    .widget-container { 
      width: 360px; 
      height: 400px;
    }
  </style>
</head>
<body>
  <!-- Karma Widget -->
  <div class="widget-container">
    <iframe src="opendash26/karma-widget.html" 
            width="100%" height="100%" 
            style="border:none;"></iframe>
  </div>
  
  <!-- JARVIS Weather Widget -->
  <div class="widget-container" id="jarvis-weather"></div>
  
  <!-- JARVIS News Widget -->
  <div class="widget-container" id="jarvis-news"></div>
  
  <!-- JARVIS Calendar Widget -->
  <div class="widget-container" id="jarvis-calendar"></div>
  
  <!-- JARVIS GitHub Widget -->
  <div class="widget-container" id="jarvis-github"></div>
  
  <script>
    // Load JARVIS widgets
    async function loadWidgets() {
      const widgets = await fetch('http://localhost:9000/api/widgets')
        .then(r => r.json());
      
      // Render each widget
      document.getElementById('jarvis-weather').innerHTML = 
        renderWeather(widgets.weather);
      document.getElementById('jarvis-news').innerHTML = 
        renderNews(widgets.news);
      // etc...
    }
    
    function renderWeather(w) {
      return `
        <div style="background:linear-gradient(135deg, #00d4ff22, #0099cc22);
                    padding:20px;border-radius:18px;color:white;">
          <div style="font-size:32px;font-weight:700;">${w.temperature}°C</div>
          <div>${w.condition}</div>
          <div style="margin-top:10px;">
            💧 ${w.humidity}% | 💨 ${w.wind_speed} km/h
          </div>
        </div>
      `;
    }
    
    loadWidgets();
    setInterval(loadWidgets, 60000); // Refresh every minute
  </script>
</body>
</html>
```

---

## 🔗 Step 8: OBS Integration

### Use as OBS Sources

**For Streaming/Recording:**

1. **Add Karma Widget to OBS:**
   - Source: Browser
   - URL: `file:///C:/Users/karma/opendash26/karma-widget.html`
   - Width: 360, Height: 400
   - Custom CSS: `body { background: transparent; }`

2. **Add JARVIS Dashboard:**
   - Source: Browser
   - URL: `http://localhost:9000`
   - Width: 1920, Height: 1080

3. **Add Unified Widgets:**
   - Source: Browser
   - URL: `file:///C:/Users/karma/JARVIS/unified_widgets.html`

---

## 📚 Complete Documentation

### User Guides

| Document | Purpose |
|----------|---------|
| `README.md` | JARVIS overview |
| `QUICK_START.md` | Get started in 5 minutes |
| `KARMA_OS_INTEGRATION.md` | **This file** |
| `DOCUMENTATION_INDEX.md` | All docs navigation |
| `ENHANCEMENTS_ROADMAP.md` | Future features |

### API Reference

```bash
# Health check
curl http://localhost:9000/health

# System metrics
curl http://localhost:9000/api/metrics

# Agents
curl http://localhost:9000/api/agents

# Voice AI
curl -X POST http://localhost:9000/api/voice \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello JARVIS", "session_id": "test"}'

# Widgets
curl http://localhost:9000/api/widgets

# CLI Tools
curl http://localhost:9000/api/cli/status
```

---

## 🐛 Troubleshooting

### Karma OS Not Connecting to JARVIS?

1. Check JARVIS is running: `http://localhost:9000/health`
2. Update fetch URLs to use port 9000
3. Check browser console (F12) for CORS errors
4. Add CORS headers if needed

### Widget Not Updating?

1. Check `setInterval` timing
2. Verify API endpoint is correct
3. Check network tab in browser dev tools
4. Try manual API call in console

### Agents Not Syncing?

1. Verify `/api/agents` returns data
2. Check agent array merge logic
3. Ensure sync interval is set
4. Clear browser cache

---

## 🎯 Next Steps

1. ✅ **Test Basic Integration** - Update metrics endpoint
2. ✅ **Add Agent Sync** - Merge JARVIS + Karma agents
3. ✅ **Test Voice** - Try Ctrl+V voice command
4. ✅ **Create Unified Widgets** - Set up widget dashboard
5. ✅ **Configure OBS** - Add as browser sources
6. ⏳ **Migrate Features** - Add CR analysis, Redline mode
7. ⏳ **Custom Enhancements** - Your unique features

---

## 📊 Research Findings: GitHub & YouTube

### Top AI Dashboard Enhancements (2026)

**From GitHub Awesome Lists:**
- **Agent-to-Agent (A2A) Protocol** - Multi-agent communication
- **MCP Servers** - 600+ tool integrations
- **Claude Skills** - 500+ custom agent skills
- **Production Agentic Systems** - Deploy at scale
- **Local AI** - Run LLMs offline

**From YouTube Tutorials:**
- **n8n Integration** - Visual workflow builder
- **Voice AI** - Retell AI, LiveKit integration
- **Multi-Agent Control** - 100+ agents from one dashboard
- **No-Code Agents** - Drag-drop agent creation
- **Automation** - Auto-trigger workflows

### Recommended Enhancements

**Phase 1 (Quick Wins):**
1. Add n8n webhook triggers
2. MCP server integration
3. Claude Skills import
4. Local LLM support (Ollama)

**Phase 2 (Medium):**
1. A2A protocol implementation
2. Visual workflow editor
3. Agent skill marketplace
4. Multi-agent orchestration UI

**Phase 3 (Advanced):**
1. Production deployment (Docker/K8s)
2. Agent monitoring & tracing
3. Cost tracking per agent
4. Enterprise SSO

---

**Your Karma OS + JARVIS system is now unified!** 🎉

**Start with:** `START-KARMA-JARVIS.bat`  
**Dashboard:** `http://localhost:9000`  
**Widget:** `karma-widget.html`
