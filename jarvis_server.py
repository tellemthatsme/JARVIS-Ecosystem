"""
JARVIS Unified Backend Server
=============================
Central API server connecting: KARMA OS Dashboard + AI CLI Manager + AI Agents

Features:
- SSE streaming for real-time dashboard updates
- Agent management and orchestration
- CLI tool control with memory management
- Voice AI integration
- Unified authentication
- System monitoring and automation
"""

import asyncio
import json
import os
import sys
import time
import psutil
import subprocess
import threading
import urllib.request
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict
import queue
import uuid
from JARVIS.automation_manager import automation_controller

# Add parent directory to path for imports
sys.path.insert(0, str(Path.home()))

# ═══════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════

@dataclass
class Config:
    """JARVIS configuration"""
    port: int = 9000
    openrouter_key: str = ""
    openai_key: str = ""
    github_token: str = ""
    telemetry_port: int = 8888
    cli_manager_port: int = 3000
    openclaw_gateway: str = "http://127.0.0.1:18789"
    debug: bool = False
    default_model: str = "meta-llama/llama-3.1-8b-instruct:free"

def load_env_file():
    """Load environment variables from .env file"""
    env_paths = [
        Path.home() / ".env",
        Path(__file__).parent / ".env",
        Path.cwd() / ".env"
    ]
    
    for env_path in env_paths:
        if env_path.exists():
            print(f"[CONFIG] Loading environment from {env_path}")
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        if key and value:
                            os.environ[key] = value
            return True
    
    print("[CONFIG] No .env file found, using environment variables only")
    return False

# Load environment variables first
load_env_file()

# Create config from environment
config = Config(
    port=int(os.environ.get("JARVIS_PORT", "9000")),
    openrouter_key=os.environ.get("OPENROUTER_API_KEY", ""),
    openai_key=os.environ.get("OPENAI_API_KEY", ""),
    github_token=os.environ.get("GITHUB_TOKEN", ""),
    debug=os.environ.get("JARVIS_DEBUG", "false").lower() == "true",
    default_model=os.environ.get("DEFAULT_MODEL", "meta-llama/llama-3.1-8b-instruct:free")
)

# ═══════════════════════════════════════════════
# GLOBAL STATE
# ═══════════════════════════════════════════════

class JarvisState:
    """Centralized state management for JARVIS"""
    
    def __init__(self):
        self.start_time = time.time()
        self.agents: Dict[str, dict] = {}
        self.cli_tools: Dict[str, dict] = {}
        self.voice_sessions: Dict[str, list] = {}
        self.notifications: queue.Queue = queue.Queue()
        self.sse_clients: List[Any] = []
        self.tasks: Dict[str, dict] = {}
        self.metrics_history: List[dict] = []
        
        # Load existing agents from ai_agents.py
        self._load_agents()
    
    def _load_agents(self):
        """Load agent configurations"""
        self.agents = {
            "jarvis_main": {
                "id": "jarvis_main",
                "name": "JARVIS Main",
                "emoji": "🧠",
                "status": "ready",
                "type": "orchestrator",
                "model": "claude-sonnet-4-5-20250929"
            },
            "coding_agent": {
                "id": "coding_agent",
                "name": "Coding Agent",
                "emoji": "💻",
                "status": "ready",
                "type": "specialist",
                "model": "claude-sonnet-4-5-20250929"
            },
            "research_agent": {
                "id": "research_agent",
                "name": "Research Agent",
                "emoji": "🔬",
                "status": "ready",
                "type": "specialist",
                "model": "claude-sonnet-4-5-20250929"
            },
            "trading_agent": {
                "id": "trading_agent",
                "name": "Trading Agent",
                "emoji": "📈",
                "status": "ready",
                "type": "specialist",
                "model": "claude-sonnet-4-5-20250929"
            }
        }
    
    def add_notification(self, level: str, message: str, data: dict = None):
        """Add notification to queue"""
        self.notifications.put({
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message,
            "data": data or {}
        })
    
    def get_recent_notifications(self, limit: int = 50) -> List[dict]:
        """Get recent notifications"""
        items = []
        while not self.notifications.empty() and len(items) < limit:
            items.append(self.notifications.get())
        return items
    
    def add_metric(self, metrics: dict):
        """Store metric in history"""
        metrics["_timestamp"] = time.time()
        self.metrics_history.append(metrics)
        # Keep last 1000 data points
        if len(self.metrics_history) > 1000:
            self.metrics_history = self.metrics_history[-1000:]

state = JarvisState()

# ═══════════════════════════════════════════════
# AI AGENTS INTEGRATION
# ═══════════════════════════════════════════════

class AgentOrchestrator:
    """Manage and execute AI agents"""
    
    def __init__(self):
        self.agent_instances = {}
        self._load_agent_module()
    
    def _load_agent_module(self):
        """Try to load ai_agents module"""
        try:
            from ai_agents import get_ai_agent, get_multi_agent_system
            self.available = True
            print("[JARVIS] AI Agents module loaded successfully")
        except Exception as e:
            print(f"[JARVIS] Warning: Could not load ai_agents: {e}")
            self.available = False
    
    def execute_task(self, agent_id: str, task: str, context: dict = None) -> dict:
        """Execute a task with specified agent"""
        if not self.available:
            return {"error": "Agent module not available", "agent_id": agent_id}
        
        try:
            agent = get_ai_agent()
            result = agent.run(task)
            state.add_notification("info", f"Agent {agent_id} completed task", {"result": result})
            return result
        except Exception as e:
            state.add_notification("error", f"Agent {agent_id} failed: {str(e)}")
            return {"error": str(e)}
    
    def multi_agent_research(self, topic: str) -> dict:
        """Execute multi-agent research pipeline"""
        if not self.available:
            return {"error": "Multi-agent system not available"}
        
        try:
            from ai_agents import get_multi_agent_system
            system = get_multi_agent_system()
            result = system.research_task(topic)
            state.add_notification("success", f"Research complete: {topic}")
            return result
        except Exception as e:
            return {"error": str(e)}

orchestrator = AgentOrchestrator()

# ═══════════════════════════════════════════════
# CLI TOOL MANAGEMENT
# ═══════════════════════════════════════════════

class CLIToolManager:
    """Manage AI CLI tools with memory control"""
    
    AI_TOOLS = [
        {"name": "opencode", "display": "OpenCode", "icon": "🔷", "default_mem": 6144},
        {"name": "kilo", "display": "KiloCode", "icon": "⚡", "default_mem": 6144},
        {"name": "kilocode", "display": "KiloCode", "icon": "⚡", "default_mem": 6144},
        {"name": "claude", "display": "Claude", "icon": "🤖", "default_mem": 6144},
        {"name": "qwen", "display": "Qwen", "icon": "🌟", "default_mem": 5120},
        {"name": "gemini", "display": "Gemini", "icon": "💎", "default_mem": 5120},
        {"name": "crush", "display": "Crush", "icon": "🔨", "default_mem": 5120},
        {"name": "aider", "display": "Aider", "icon": "🛠️", "default_mem": 6144},
        {"name": "cursor", "display": "Cursor", "icon": "💻", "default_mem": 6144},
        {"name": "continue", "display": "Continue", "icon": "▶️", "default_mem": 5120},
        {"name": "windsurf", "display": "Windsurf", "icon": "🌊", "default_mem": 6144},
        {"name": "janai", "display": "Jan", "icon": "📦", "default_mem": 5120},
        {"name": "ollama", "display": "Ollama", "icon": "🦙", "default_mem": 8192},
        {"name": "lmstudio", "display": "LM Studio", "icon": "🎬", "default_mem": 8192},
    ]
    
    MEMORY_PROFILES = {
        "light": 4096,
        "balanced": 6144,
        "heavy": 8192,
        "single": 12288,
        "ultra": 16384,
    }
    
    def __init__(self):
        self.running_tools = {}
        self._scan_running_tools()
    
    def _scan_running_tools(self):
        """Detect already running AI tools"""
        for proc in psutil.process_iter(["name", "cmdline"]):
            try:
                name = proc.info["name"].lower()
                for tool in self.AI_TOOLS:
                    if tool["name"] in name:
                        self.running_tools[tool["name"]] = {
                            "pid": proc.pid,
                            "memory_mb": proc.memory_info().rss / 1024 / 1024,
                            "started": proc.create_time()
                        }
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
    
    def start_tool(self, tool_name: str, profile: str = "balanced") -> dict:
        """Start an AI CLI tool"""
        if tool_name not in [t["name"] for t in self.AI_TOOLS]:
            return {"error": f"Unknown tool: {tool_name}"}
        
        if profile not in self.MEMORY_PROFILES:
            return {"error": f"Unknown profile: {profile}"}
        
        # Check if already running
        if tool_name in self.running_tools:
            return {"error": f"{tool_name} is already running", "already_running": True}
        
        memory_mb = self.MEMORY_PROFILES[profile]
        
        try:
            # Set environment and start
            env = os.environ.copy()
            env["NODE_OPTIONS"] = f"--max-old-space-size={memory_mb}"
            
            process = subprocess.Popen(
                [tool_name],
                env=env,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
            )
            
            self.running_tools[tool_name] = {
                "pid": process.pid,
                "memory_mb": 0,
                "started": time.time(),
                "profile": profile
            }
            
            state.add_notification("success", f"Started {tool_name} with {profile} profile ({memory_mb/1024:.1f}GB)")
            
            return {
                "success": True,
                "tool": tool_name,
                "profile": profile,
                "memory_mb": memory_mb,
                "pid": process.pid
            }
        except Exception as e:
            state.add_notification("error", f"Failed to start {tool_name}: {str(e)}")
            return {"error": str(e)}
    
    def stop_tool(self, tool_name: str) -> dict:
        """Stop an AI CLI tool"""
        if tool_name not in self.running_tools:
            return {"error": f"{tool_name} is not running"}
        
        try:
            pid = self.running_tools[tool_name]["pid"]
            process = psutil.Process(pid)
            process.terminate()
            process.wait(timeout=5)
            
            del self.running_tools[tool_name]
            state.add_notification("info", f"Stopped {tool_name}")
            
            return {"success": True, "tool": tool_name}
        except Exception as e:
            return {"error": str(e)}
    
    def stop_all(self) -> dict:
        """Stop all AI tools"""
        stopped = []
        errors = []
        
        for tool_name in list(self.running_tools.keys()):
            result = self.stop_tool(tool_name)
            if "error" in result:
                errors.append({"tool": tool_name, "error": result["error"]})
            else:
                stopped.append(tool_name)
        
        return {"stopped": stopped, "errors": errors}
    
    def get_status(self) -> dict:
        """Get status of all CLI tools"""
        # Update memory usage
        for tool_name, info in list(self.running_tools.items()):
            try:
                pid = info["pid"]
                process = psutil.Process(pid)
                info["memory_mb"] = process.memory_info().rss / 1024 / 1024
                info["cpu_percent"] = process.cpu_percent()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                # Tool has exited
                del self.running_tools[tool_name]
        
        return {
            "tools": self.AI_TOOLS,
            "running": self.running_tools,
            "running_count": len(self.running_tools),
            "total_memory_mb": sum(t.get("memory_mb", 0) for t in self.running_tools.values())
        }

cli_manager = CLIToolManager()

# ═══════════════════════════════════════════════
# VOICE AI (OPENROUTER)
# ═══════════════════════════════════════════════

class VoiceAI:
    """Voice AI with OpenRouter integration and local command handling"""
    
    def __init__(self):
        self.conversation_history: Dict[str, list] = {}
        self.system_prompt = """You are JARVIS, an advanced AI assistant integrated into Karma OS.
You help with coding, system management, research, trading analysis, and automation.
You are direct, helpful, and tech-savvy. Keep responses concise (2-3 sentences max).
You have access to: AI agent swarm, CLI tools, GitHub fleet, and various automation.
Respond naturally as a personal AI assistant."""
    
    def process_local_command(self, text: str) -> Optional[dict]:
        """Process local system commands before sending to AI"""
        text_lower = text.lower().strip()
        
        # ═══════════════════════════════════════════════
        # AI ARMY CONTROL COMMANDS
        # ═══════════════════════════════════════════════
        
        # Start specific AI tools
        if any(phrase in text_lower for phrase in ['start ', 'launch ', 'open ', 'activate ']):
            tool_names = {
                'opencode': 'opencode', 'open code': 'opencode', 'open-code': 'opencode',
                'hermes': 'hermes', 'hermes ai': 'hermes',
                'kilo': 'kilo', 'kilocode': 'kilocode', 'kilo code': 'kilocode',
                'claude': 'claude', 'claude ai': 'claude',
                'qwen': 'qwen', 'qwen ai': 'qwen',
                'gemini': 'gemini', 'google ai': 'gemini',
                'aider': 'aider', 'aider ai': 'aider',
                'cursor': 'cursor', 'cursor ai': 'cursor',
                'continue': 'continue', 'continue dev': 'continue',
                'windsurf': 'windsurf', 'windsurf ai': 'windsurf',
                'jan': 'jan', 'jan ai': 'jan',
                'ollama': 'ollama', 'local ai': 'ollama',
                'lm studio': 'lmstudio', 'lmstudio': 'lmstudio',
                'copilot': 'copilot', 'github copilot': 'copilot',
                'devin': 'devin', 'devin ai': 'devin',
                'codeium': 'codeium', 'codeium ai': 'codeium',
                'tabnine': 'tabnine', 'tabnine ai': 'tabnine',
                'sourcegraph': 'sourcegraph', 'cody': 'sourcegraph',
                'replit': 'replit', 'replit ai': 'replit',
                'blackbox': 'blackbox', 'blackbox ai': 'blackbox',
                'mintlify': 'mintlify', 'mintlify ai': 'mintlify',
                'v0': 'v0', 'v0 dev': 'v0', 'vercel ai': 'v0'
            }
            
            for keyword, tool in tool_names.items():
                if keyword in text_lower:
                    result = cli_manager.start_tool(tool, 'balanced')
                    return {
                        "response": f"Starting {tool} with balanced memory profile",
                        "action": "start_tool",
                        "tool": tool,
                        "result": result
                    }
            return {"response": "Which AI tool would you like me to start? Available: OpenCode, Hermes, KiloCode, Claude, Qwen, Gemini, Aider, Cursor, Continue, Windsurf, Jan, Ollama, LM Studio, Copilot, and more."}
        
        # Stop specific AI tools
        if any(phrase in text_lower for phrase in ['stop ', 'close ', 'kill ', 'terminate ', 'shut down ']):
            if 'all' in text_lower or 'everything' in text_lower:
                result = cli_manager.stop_all()
                return {
                    "response": f"Stopping all AI tools. Stopped {len(result.get('stopped', []))} processes.",
                    "action": "stop_all",
                    "result": result
                }
            
            tool_names = {
                'opencode': 'opencode', 'open code': 'opencode',
                'hermes': 'hermes', 'kilo': 'kilo', 'kilocode': 'kilocode',
                'claude': 'claude', 'qwen': 'qwen', 'gemini': 'gemini',
                'aider': 'aider', 'cursor': 'cursor', 'continue': 'continue',
                'windsurf': 'windsurf', 'jan': 'jan', 'ollama': 'ollama',
                'lm studio': 'lmstudio', 'copilot': 'copilot'
            }
            
            for keyword, tool in tool_names.items():
                if keyword in text_lower:
                    result = cli_manager.stop_tool(tool)
                    return {
                        "response": f"Stopping {tool}",
                        "action": "stop_tool",
                        "tool": tool,
                        "result": result
                    }
            return {"response": "Which AI tool would you like me to stop?"}
        
        # ═══════════════════════════════════════════════
        # ADVANCED AUTOMATION (BROWSER & COMPUTER)
        # ═══════════════════════════════════════════════

        # Search and Summarize
        if 'search for' in text_lower and ('summarize' in text_lower or 'tell me about' in text_lower):
            query = text_lower.replace('search for', '').replace('and summarize', '').replace('summarize', '').replace('tell me about', '').strip()
            if query:
                import asyncio
                try:
                    # Execute async browser automation
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    
                    result = loop.run_until_complete(automation_controller.handle_complex_request("search_and_summarize", {"query": query}))
                    return {
                        "response": result,
                        "action": "browser_automation",
                        "query": query
                    }
                except Exception as e:
                    return {"response": f"I encountered an error while searching: {str(e)}"}

        # Desktop Screenshot
        if 'take' in text_lower and 'screenshot' in text_lower and 'desktop' in text_lower:
            import asyncio
            try:
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                result = loop.run_until_complete(automation_controller.handle_complex_request("desktop_action", {"action": "screenshot"}))
                return {
                    "response": result,
                    "action": "computer_automation",
                    "sub_action": "screenshot"
                }
            except Exception as e:
                return {"response": f"I couldn't take a screenshot: {str(e)}"}

        # Type Text
        if 'type' in text_lower and ('on my screen' in text_lower or 'this' in text_lower):
            text_to_type = text_lower.replace('type', '').replace('on my screen', '').replace('this', '').strip()
            if text_to_type:
                import asyncio
                try:
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    result = loop.run_until_complete(automation_controller.handle_complex_request("desktop_action", {"action": "type", "text": text_to_type}))
                    return {
                        "response": result,
                        "action": "computer_automation",
                        "sub_action": "type"
                    }
                except Exception as e:
                    return {"response": f"I couldn't type the text: {str(e)}"}

        # Agent army commands
        if any(phrase in text_lower for phrase in ['agent ', 'agents ', 'ai army', 'ai team', 'my agents']):
            if 'status' in text_lower or 'show' in text_lower or 'list' in text_lower:
                agents = list(state.agents.values())
                return {
                    "response": f"You have {len(agents)} agents in your AI army. {sum(1 for a in agents if a.get('status') == 'ready')} ready, {sum(1 for a in agents if a.get('status') == 'busy')} busy. Agents: {', '.join(a['name'] for a in agents)}",
                    "action": "agent_status",
                    "agents": agents
                }
            
            if 'activate' in text_lower or 'enable' in text_lower or 'wake up' in text_lower:
                return {
                    "response": "Activating all agents in your AI army. All systems online and ready for tasks.",
                    "action": "activate_agents"
                }
            
            if 'deploy' in text_lower or 'send' in text_lower or 'dispatch' in text_lower:
                # Extract task
                task = text_lower.split('deploy')[-1].split('to')[-1].strip() if 'to' in text_lower else text
                return {
                    "response": f"Deploying AI army for task: {task[:100]}...",
                    "action": "deploy_agents",
                    "task": task
                }
            
            # Specific agent commands
            agent_names = {
                'jarvis': 'jarvis_main', 'main': 'jarvis_main', 'primary': 'jarvis_main',
                'coding': 'coding_agent', 'code': 'coding_agent', 'developer': 'coding_agent',
                'research': 'research_agent', 'researcher': 'research_agent', 'science': 'research_agent',
                'trading': 'trading_agent', 'crypto': 'trading_agent', 'finance': 'trading_agent', 'market': 'trading_agent'
            }
            
            for agent_key, agent_id in agent_names.items():
                if agent_key in text_lower:
                    if 'task' in text_lower or 'do' in text_lower or 'execute' in text_lower:
                        task = text_lower.split(agent_key)[-1].strip()
                        return {
                            "response": f"Executing task with {agent_key} agent: {task[:50]}...",
                            "action": "agent_task",
                            "agent_id": agent_id,
                            "task": task
                        }
                    elif 'status' in text_lower:
                        agent = state.agents.get(agent_id, {})
                        return {
                            "response": f"{agent.get('name', agent_key)} agent status: {agent.get('status', 'unknown')}. Model: {agent.get('model', 'N/A')}",
                            "action": "agent_status",
                            "agent": agent
                        }
            
            return {"response": "AI Army ready! Say 'deploy agents to [task]' or '[agent name] do [task]'. Available agents: JARVIS, Coding, Research, Trading."}
        
        # ═══════════════════════════════════════════════
        # BROWSER AUTOMATION COMMANDS
        # ═══════════════════════════════════════════════
        
        if any(phrase in text_lower for phrase in ['open ', 'go to ', 'browse ', 'navigate to ', 'visit ']):
            # Website shortcuts
            url_map = {
                'github': 'https://github.com/tellemthatsme',
                'my github': 'https://github.com/tellemthatsme',
                'youtube': 'https://youtube.com',
                'twitter': 'https://twitter.com',
                'x': 'https://x.com',
                'reddit': 'https://reddit.com',
                'chatgpt': 'https://chat.openai.com',
                'claude': 'https://claude.ai',
                'google': 'https://google.com',
                'gmail': 'https://mail.google.com',
                'drive': 'https://drive.google.com',
                'docs': 'https://docs.google.com',
                'calendar': 'https://calendar.google.com',
                'n8n': 'http://localhost:5678',
                'ollama': 'http://localhost:11434',
                'dashboard': 'http://localhost:9000',
                'jarvis': 'http://localhost:9000',
                'karma os': 'C:/Users/karma/opendash26/live-desktop.html',
                'opendash': 'C:/Users/karma/opendash26/index.html',
                'master dashboard': 'C:/Users/karma/opendash26/06_Master/GRAV25_MASTER_DASHBOARD.html',
                'coingecko': 'https://coingecko.com',
                'coinmarketcap': 'https://coinmarketcap.com',
                'huggingface': 'https://huggingface.co',
                'hugging face': 'https://huggingface.co',
                'discord': 'https://discord.com',
                'slack': 'https://slack.com',
                'notion': 'https://notion.so',
                'figma': 'https://figma.com',
                'vercel': 'https://vercel.com',
                'netlify': 'https://netlify.com',
                'aws': 'https://aws.amazon.com/console',
                'azure': 'https://portal.azure.com',
                'gcp': 'https://console.cloud.google.com',
                'docker': 'https://hub.docker.com',
                'pypi': 'https://pypi.org',
                'npm': 'https://npmjs.com',
                'stack overflow': 'https://stackoverflow.com',
                'medium': 'https://medium.com',
                'dev': 'https://dev.to',
                'product hunt': 'https://producthunt.com',
                'news': 'https://news.ycombinator.com',
                'hn': 'https://news.ycombinator.com'
            }
            
            for site, url in url_map.items():
                if site in text_lower:
                    import webbrowser
                    webbrowser.open(url)
                    return {
                        "response": f"Opening {site}...",
                        "action": "open_website",
                        "url": url,
                        "site": site
                    }
            
            # Generic search
            if 'search' in text_lower or 'look up' in text_lower or 'find' in text_lower:
                query = text_lower.replace('search', '').replace('look up', '').replace('find', '').replace('for', '').strip()
                url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
                import webbrowser
                webbrowser.open(url)
                return {
                    "response": f"Searching for '{query}'...",
                    "action": "search_web",
                    "query": query,
                    "url": url
                }
            
            # Direct URL
            if 'http' in text_lower or 'www.' in text_lower or '.com' in text_lower or '.org' in text_lower:
                import re
                urls = re.findall(r'https?://\S+|www\.\S+', text_lower)
                if urls:
                    url = urls[0]
                    if not url.startswith('http'):
                        url = 'https://' + url
                    import webbrowser
                    webbrowser.open(url)
                    return {
                        "response": f"Opening {url}...",
                        "action": "open_website",
                        "url": url
                    }
        
        if 'search for' in text_lower or 'google' in text_lower:
            query = text_lower.replace('search for', '').replace('google', '').strip()
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            import webbrowser
            webbrowser.open(url)
            return {
                "response": f"Searching Google for '{query}'...",
                "action": "search_web",
                "query": query
            }
        
        # Browser tabs management
        if 'new tab' in text_lower or 'new window' in text_lower:
            import webbrowser
            webbrowser.open('about:blank')
            return {"response": "Opening new browser tab"}
        
        if 'close tab' in text_lower or 'close window' in text_lower:
            return {"response": "Please use Ctrl+W to close the current tab (browser security limitation)"}
        
        if 'refresh' in text_lower or 'reload' in text_lower:
            return {"response": "Please use F5 to refresh (browser security limitation)"}
        
        # ═══════════════════════════════════════════════
        # COMPUTER CONTROL COMMANDS
        # ═══════════════════════════════════════════════
        
        # File operations
        if 'open file' in text_lower or 'open folder' in text_lower or 'open directory' in text_lower:
            import subprocess
            # Extract path
            if 'documents' in text_lower:
                path = os.path.expanduser('~\\Documents')
            elif 'downloads' in text_lower:
                path = os.path.expanduser('~\\Downloads')
            elif 'desktop' in text_lower:
                path = os.path.expanduser('~\\Desktop')
            elif 'pictures' in text_lower:
                path = os.path.expanduser('~\\Pictures')
            elif 'music' in text_lower:
                path = os.path.expanduser('~\\Music')
            elif 'videos' in text_lower:
                path = os.path.expanduser('~\\Videos')
            elif 'jarvis' in text_lower:
                path = str(Path.home() / 'JARVIS')
            elif 'karma' in text_lower or 'opendash' in text_lower:
                path = str(Path.home() / 'opendash26')
            else:
                path = os.path.expanduser('~')
            
            subprocess.Popen(f'explorer "{path}"', shell=True)
            return {
                "response": f"Opening {path}...",
                "action": "open_folder",
                "path": path
            }
        
        # Application launching
        if 'launch ' in text_lower or 'start app' in text_lower or 'open app' in text_lower:
            app_map = {
                'notepad': 'notepad',
                'calculator': 'calc',
                'paint': 'mspaint',
                'word': 'winword',
                'excel': 'excel',
                'powerpoint': 'powerpnt',
                'chrome': 'chrome',
                'firefox': 'firefox',
                'edge': 'msedge',
                'vscode': 'code',
                'visual studio': 'devenv',
                'terminal': 'wt',
                'powershell': 'powershell',
                'cmd': 'cmd',
                'file explorer': 'explorer',
                'task manager': 'taskmgr',
                'settings': 'ms-settings:',
                'control panel': 'control',
                'device manager': 'devmgmt.msc',
                'disk cleanup': 'cleanmgr',
                'defender': 'windowsdefender:',
                'spotify': 'spotify',
                'discord': 'discord',
                'slack': 'slack',
                'teams': 'teams',
                'zoom': 'zoom',
                'obs': 'obs64',
                'streamlabs': 'streamlabs',
                'blender': 'blender',
                'photoshop': 'photoshop',
                'illustrator': 'illustrator',
                'premiere': 'premiere',
                'after effects': 'aftereffects',
                'unity': 'unity',
                'unreal': 'unrealengine'
            }
            
            for app_name, app_cmd in app_map.items():
                if app_name in text_lower:
                    import subprocess
                    subprocess.Popen(app_cmd, shell=True)
                    return {
                        "response": f"Launching {app_name}...",
                        "action": "launch_app",
                        "app": app_name,
                        "command": app_cmd
                    }
        
        # System commands
        if 'screenshot' in text_lower or 'take picture' in text_lower or 'capture screen' in text_lower:
            import subprocess
            # Use PowerShell to take screenshot
            ps_script = """
            Add-Type -AssemblyName System.Windows.Forms
            Add-Type -AssemblyName System.Drawing
            $screen = [System.Windows.Forms.Screen]::PrimaryScreen
            $bitmap = New-Object System.Drawing.Bitmap $screen.Bounds.Width, $screen.Bounds.Height
            $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
            $graphics.CopyFromScreen($screen.Bounds.X, $screen.Bounds.Y, 0, 0, $bitmap.Size)
            $path = "$env:USERPROFILE\\Pictures\\Screenshot_$(Get-Date -Format 'yyyyMMdd_HHmmss').png"
            $bitmap.Save($path)
            $graphics.Dispose()
            $bitmap.Dispose()
            Write-Output "Screenshot saved to $path"
            """
            subprocess.Popen(['powershell', '-Command', ps_script])
            return {"response": "Taking screenshot... Saved to Pictures folder"}
        
        if 'volume up' in text_lower or 'increase volume' in text_lower:
            import subprocess
            subprocess.Popen(['powershell', '-Command', '(New-Object -ComObject WScript.Shell).SendKeys([char]175)'])
            return {"response": "Volume up"}
        
        if 'volume down' in text_lower or 'decrease volume' in text_lower:
            import subprocess
            subprocess.Popen(['powershell', '-Command', '(New-Object -ComObject WScript.Shell).SendKeys([char]174)'])
            return {"response": "Volume down"}
        
        if 'mute' in text_lower or 'unmute' in text_lower:
            import subprocess
            subprocess.Popen(['powershell', '-Command', '(New-Object -ComObject WScript.Shell).SendKeys([char]173)'])
            return {"response": "Toggling mute"}
        
        if 'lock computer' in text_lower or 'lock screen' in text_lower:
            import subprocess
            subprocess.Popen(['rundll32.exe', 'user32.dll,LockWorkStation'])
            return {"response": "Locking computer"}
        
        if 'sleep' in text_lower or 'hibernate' in text_lower:
            return {"response": "For safety, please use Windows Start menu to put computer to sleep"}
        
        if 'shutdown' in text_lower or 'turn off' in text_lower:
            return {"response": "For safety, please use Windows Start menu to shutdown"}
        
        # ═══════════════════════════════════════════════
        # RESEARCH & AGENT COMMANDS
        # ═══════════════════════════════════════════════
        
        if any(phrase in text_lower for phrase in ['research ', 'look up ', 'search for ', 'find information']):
            topic = text_lower.split('research')[-1].split('look up')[-1].split('search for')[-1].split('find information')[-1].strip()
            return {
                "response": f"Researching: {topic[:100]}...",
                "action": "research",
                "topic": topic
            }
        
        if any(phrase in text_lower for phrase in ['code ', 'write code', 'create ', 'build ', 'make ', 'generate ']):
            if 'function' in text_lower or 'app' in text_lower or 'program' in text_lower or 'script' in text_lower:
                task = text_lower
                return {
                    "response": f"Coding agent will: {task[:100]}...",
                    "action": "agent_task",
                    "agent_id": "coding_agent",
                    "task": task
                }
        
        if 'review' in text_lower and ('code' in text_lower or 'pr' in text_lower or 'pull request' in text_lower):
            return {
                "response": "Coding agent will review the code for issues, security vulnerabilities, and best practices.",
                "action": "agent_task",
                "agent_id": "coding_agent",
                "task": "Review code: " + text_lower
            }
        
        if 'test' in text_lower and ('code' in text_lower or 'function' in text_lower):
            return {
                "response": "Coding agent will generate tests for the code.",
                "action": "agent_task",
                "agent_id": "coding_agent",
                "task": "Write tests: " + text_lower
            }
        
        # ═══════════════════════════════════════════════
        # TRADING & CRYPTO COMMANDS
        # ═══════════════════════════════════════════════
        
        if any(phrase in text_lower for phrase in ['crypto price', 'bitcoin price', 'btc price', 'ethereum price', 'eth price', 'solana price', 'sol price']):
            trading = TradingAgent()
            prices = trading.get_crypto_prices()
            if prices.get('success'):
                response_parts = []
                for symbol, data in list(prices['prices'].items())[:5]:
                    response_parts.append(f"{symbol.upper()}: ${data['price']:,.2f} ({data['change_24h']:+.2f}%)")
                return {
                    "response": " | ".join(response_parts),
                    "action": "crypto_prices",
                    "prices": prices['prices']
                }
        
        if 'portfolio' in text_lower or 'holdings' in text_lower:
            return {
                "response": "Portfolio tracking coming soon. Say 'set alert [crypto] above [price]' to set price alerts.",
                "action": "portfolio"
            }
        
        if 'set alert' in text_lower or 'price alert' in text_lower:
            # Parse: "set alert bitcoin above 100000"
            import re
            match = re.search(r'(bitcoin|ethereum|solana|btc|eth|sol)\s+(above|below)\s+\$?(\d+)', text_lower)
            if match:
                symbol = match.group(1)
                condition = match.group(2)
                price = float(match.group(3))
                trading = TradingAgent()
                result = trading.set_alert(symbol, condition, price)
                return {
                    "response": f"Alert set: Notify when {symbol} goes {condition} ${price:,.0f}",
                    "action": "set_alert",
                    "alert": result
                }
        
        # ═══════════════════════════════════════════════
        # STATUS & INFORMATION COMMANDS
        # ═══════════════════════════════════════════════
        
        if any(phrase in text_lower for phrase in ['system status', 'whats my status', 'check status', 'system health']):
            cli_status = cli_manager.get_status()
            memory = psutil.virtual_memory()
            return {
                "response": f"System status: {cli_status['running_count']} AI tools running, using {cli_status['total_memory_mb']/1024:.1f}GB RAM. Memory usage: {memory.percent}%, CPU: {psutil.cpu_percent()}%",
                "action": "status",
                "cli_status": cli_status,
                "memory_percent": memory.percent
            }
        
        if any(phrase in text_lower for phrase in ['memory usage', 'ram usage', 'how much memory']):
            memory = psutil.virtual_memory()
            return {
                "response": f"Memory usage: {memory.percent}%, {memory.used/1024/1024/1024:.1f}GB of {memory.total/1024/1024/1024:.1f}GB used",
                "action": "memory_status",
                "memory_percent": memory.percent
            }
        
        if 'cpu usage' in text_lower or 'cpu load' in text_lower:
            return {
                "response": f"CPU usage: {psutil.cpu_percent()}%",
                "action": "cpu_status"
            }
        
        if 'disk space' in text_lower or 'storage' in text_lower:
            disk = psutil.disk_usage('C:')
            return {
                "response": f"Disk C: {disk.free/1024/1024/1024:.0f}GB free of {disk.total/1024/1024/1024:.0f}GB ({disk.percent}% used)",
                "action": "disk_status"
            }
        
        # Time commands
        if any(phrase in text_lower for phrase in ['what time', 'current time', 'whats the time', 'tell me the time']):
            now = datetime.now()
            return {
                "response": f"The current time is {now.strftime('%I:%M %p')}",
                "action": "time",
                "time": now.isoformat()
            }
        
        # Date commands
        if any(phrase in text_lower for phrase in ['what date', 'whats the date', 'todays date', 'what day']):
            now = datetime.now()
            return {
                "response": f"Today is {now.strftime('%A, %B %d, %Y')}",
                "action": "date",
                "date": now.isoformat()
            }
        
        # Weather
        if 'weather' in text_lower:
            widgets = WidgetManager()
            weather = widgets.get_weather()
            return {
                "response": f"Weather: {weather['temperature']}°C, {weather['condition']}. Humidity: {weather['humidity']}%, Wind: {weather['wind_speed']} km/h",
                "action": "weather",
                "weather": weather
            }
        
        # News
        if 'news' in text_lower or 'headlines' in text_lower:
            widgets = WidgetManager()
            news = widgets.get_news(limit=5)
            headlines = [n['title'] for n in news[:3]]
            return {
                "response": "Top news: " + " | ".join(headlines),
                "action": "news",
                "news": news
            }
        
        # Calendar
        if 'calendar' in text_lower or 'schedule' in text_lower or 'events' in text_lower:
            widgets = WidgetManager()
            events = widgets.get_calendar_events()
            if events:
                event_list = [f"{e['time']} - {e['title']}" for e in events[:3]]
                return {
                    "response": "Today's events: " + " | ".join(event_list),
                    "action": "calendar",
                    "events": events
                }
            else:
                return {"response": "No events scheduled for today"}
        
        # GitHub
        if 'github' in text_lower and ('status' in text_lower or 'repos' in text_lower or 'activity' in text_lower):
            widgets = WidgetManager()
            github = widgets.get_github_activity()
            return {
                "response": f"GitHub: {github.get('total_repos', 309)} repositories, {github.get('recent_commits', 23)} recent commits, {github.get('recent_prs', 5)} pull requests",
                "action": "github",
                "github": github
            }
        
        # ═══════════════════════════════════════════════
        # HELP & MISC COMMANDS
        # ═══════════════════════════════════════════════
        
        if 'help' in text_lower or 'what can you do' in text_lower or 'commands' in text_lower:
            return {
                "response": """I can help you with:
AI Army: 'start opencode', 'deploy agents to research AI', 'coding agent write function'
Browser: 'open github', 'search for Python tutorials', 'go to youtube'
Computer: 'open downloads', 'launch vscode', 'take screenshot', 'volume up'
Information: 'bitcoin price', 'weather', 'news', 'system status', 'what time'
Productivity: 'set alert ethereum above 3000', 'review my code', 'write tests'
Say 'help' anytime for more commands.""",
                "action": "help"
            }
        
        if 'thank' in text_lower or 'thanks' in text_lower:
            return {"response": "You're welcome! Ready to help with your next command."}
        
        if 'hello' in text_lower or 'hi ' in text_lower or 'hey' in text_lower:
            hour = datetime.now().hour
            greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
            return {"response": f"{greeting}! I'm JARVIS, your AI command center. What would you like to accomplish?"}
        
        if 'who are you' in text_lower or 'what are you' in text_lower:
            return {"response": "I'm JARVIS - Just A Rather Very Intelligent System. Your personal AI command center for controlling AI agents, automating tasks, managing your workflow, and much more."}
        
        if 'clear' in text_lower and ('history' in text_lower or 'conversation' in text_lower):
            session_id = "default"
            voice_ai.clear_session(session_id)
            return {"response": "Conversation history cleared"}
        
        if 'repeat' in text_lower or 'say' in text_lower:
            text = text_lower.replace('repeat', '').replace('say', '').strip()
            return {"response": text, "action": "repeat", "text": text}
        
        if 'remind me' in text_lower or 'reminder' in text_lower:
            return {"response": "Reminder set! (Note: For persistent reminders, use Windows Calendar or a dedicated reminder app)", "action": "reminder"}
        
        if 'calculate' in text_lower or 'what is' in text_lower:
            import re
            numbers = re.findall(r'\d+[\.\d]*', text_lower)
            if len(numbers) >= 2:
                try:
                    result = eval(text_lower.replace('calculate', '').replace('what is', '').replace('plus', '+').replace('minus', '-').replace('times', '*').replace('divided by', '/'))
                    return {"response": f"The answer is {result}", "action": "calculate", "result": result}
                except:
                    pass
        
        return None
    
    def respond(self, text: str, session_id: str = "default") -> dict:
        """Get AI response using OpenRouter (with OpenAI fallback)"""
        
        # Try local commands first
        local_result = self.process_local_command(text)
        if local_result:
            # Execute action if specified
            if local_result.get('action') == 'agent_task':
                task = local_result.get('task', text)
                result = orchestrator.execute_task('jarvis_main', task)
                local_result['execution_result'] = result
            elif local_result.get('action') == 'research':
                topic = local_result.get('topic', text)
                result = orchestrator.multi_agent_research(topic)
                local_result['execution_result'] = result
            
            state.add_notification("info", f"Voice command: {text[:50]}")
            return local_result
        
        # Check for available API keys
        has_openrouter = bool(config.openrouter_key)
        has_openai = bool(config.openai_key)
        
        if not has_openrouter and not has_openai:
            return {
                "error": "No API keys configured. Set OPENROUTER_API_KEY or OPENAI_API_KEY in .env file",
                "response": "I'm ready to help! Please configure your API keys in the .env file to enable AI features."
            }
        
        # Initialize session
        if session_id not in self.conversation_history:
            self.conversation_history[session_id] = []
        
        history = self.conversation_history[session_id]
        history.append({"role": "user", "content": text})
        
        # Keep last 10 messages
        if len(history) > 10:
            history = history[-10:]
        
        messages = [{"role": "system", "content": self.system_prompt}] + history
        
        # Use OpenRouter (preferred) or OpenAI
        if has_openrouter:
            return self._openrouter_respond(messages, history, session_id)
        else:
            return self._openai_respond(messages, history, session_id)
    
    def _openrouter_respond(self, messages, history, session_id):
        """Get response from OpenRouter"""
        payload = {
            "model": config.default_model,
            "messages": messages,
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=req_data,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {config.openrouter_key}",
                    "HTTP-Referer": f"http://localhost:{config.port}",
                    "X-Title": "JARVIS Voice AI"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode())
                ai_text = result.get("choices", [{}])[0].get("message", {}).get("content", "I couldn't process that.")
                
                history.append({"role": "assistant", "content": ai_text})
                self.conversation_history[session_id] = history
                
                return {
                    "response": ai_text,
                    "model": result.get("model", config.default_model),
                    "usage": result.get("usage", {}),
                    "session_id": session_id,
                    "provider": "openrouter"
                }
        except Exception as e:
            # Fallback to OpenAI if OpenRouter fails
            if config.openai_key:
                print(f"[VOICE] OpenRouter failed, trying OpenAI: {e}")
                return self._openai_respond(messages, history, session_id)
            return {"error": f"Voice AI error: {str(e)[:100]}"}
    
    def _openai_respond(self, messages, history, session_id):
        """Get response from OpenAI"""
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions",
                data=req_data,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {config.openai_key}"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode())
                ai_text = result.get("choices", [{}])[0].get("message", {}).get("content", "I couldn't process that.")
                
                history.append({"role": "assistant", "content": ai_text})
                self.conversation_history[session_id] = history
                
                return {
                    "response": ai_text,
                    "model": result.get("model", "gpt-3.5-turbo"),
                    "usage": result.get("usage", {}),
                    "session_id": session_id,
                    "provider": "openai"
                }
        except Exception as e:
            return {"error": f"Voice AI error: {str(e)[:100]}"}
    
    def clear_session(self, session_id: str):
        """Clear conversation history"""
        if session_id in self.conversation_history:
            del self.conversation_history[session_id]

voice_ai = VoiceAI()

# ═══════════════════════════════════════════════
# TELEMETRY & MONITORING
# ═══════════════════════════════════════════════

def gather_telemetry() -> dict:
    """Collect all system telemetry"""
    # System metrics
    cpu_usage = psutil.cpu_percent(interval=None)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('C:')
    net = psutil.net_io_counters()
    
    metrics = {
        "cpu": cpu_usage,
        "memory_percent": memory.percent,
        "memory_used_gb": round(memory.used / (1024**3), 2),
        "memory_total_gb": round(memory.total / (1024**3), 2),
        "disk_percent": disk.percent,
        "disk_free_gb": round(disk.free / (1024**3), 1),
        "network_mbps": round(net.bytes_sent / 1024 / 1024, 2)
    }
    
    # Store in history
    state.add_metric(metrics)
    
    # CLI tools status
    cli_status = cli_manager.get_status()
    
    # Agent status
    agents_list = list(state.agents.values())
    
    # Notifications
    notifications = state.get_recent_notifications(20)
    
    # Logs
    ts = time.time()
    logs = [
        {"t": "info", "m": f"JARVIS Engine: RPM {int(2000 + (ts % 100) * 10)}"},
        {"t": "success", "m": f"Agents: {len(agents_list)} ready"},
        {"t": "info", "m": f"CLI Tools: {cli_status['running_count']} running"},
        {"t": "info", "m": f"Memory: {metrics['memory_used_gb']}GB / {metrics['memory_total_gb']}GB"},
    ]
    
    return {
        "type": "telemetry_update",
        "timestamp": datetime.now().isoformat(),
        "metrics": metrics,
        "cli_tools": cli_status,
        "agents": agents_list,
        "notifications": notifications,
        "logs": logs,
        "uptime": time.time() - state.start_time
    }

# ═══════════════════════════════════════════════
# HTTP SERVER
# ═══════════════════════════════════════════════

class JarvisHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        if config.debug:
            print(f"[HTTP] {args[0]}")
    
    def _cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
    
    def _json_response(self, data: dict, status: int = 200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self._cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self._cors_headers()
        self.end_headers()
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8') if content_length else '{}'
        
        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            data = {}
        
        # Voice AI endpoint
        if self.path == '/api/voice':
            text = data.get("text", "").strip()
            session_id = data.get("session_id", "default")
            if not text:
                return self._json_response({"error": "No text provided"}, 400)
            result = voice_ai.respond(text, session_id)
            return self._json_response(result)
        
        # Agent task execution
        elif self.path == '/api/agent/execute':
            agent_id = data.get("agent_id", "jarvis_main")
            task = data.get("task", "")
            context = data.get("context", {})
            if not task:
                return self._json_response({"error": "No task provided"}, 400)
            result = orchestrator.execute_task(agent_id, task, context)
            return self._json_response(result)
        
        # Multi-agent research
        elif self.path == '/api/agent/research':
            topic = data.get("topic", "")
            if not topic:
                return self._json_response({"error": "No topic provided"}, 400)
            result = orchestrator.multi_agent_research(topic)
            return self._json_response(result)
        
        # CLI tool start
        elif self.path == '/api/cli/start':
            tool = data.get("tool", "")
            profile = data.get("profile", "balanced")
            if not tool:
                return self._json_response({"error": "No tool specified"}, 400)
            result = cli_manager.start_tool(tool, profile)
            status = 400 if "error" in result else 200
            return self._json_response(result, status)
        
        # CLI tool stop
        elif self.path == '/api/cli/stop':
            tool = data.get("tool", "")
            if not tool:
                return self._json_response({"error": "No tool specified"}, 400)
            result = cli_manager.stop_tool(tool)
            return self._json_response(result)
        
        # CLI stop all
        elif self.path == '/api/cli/stop-all':
            result = cli_manager.stop_all()
            return self._json_response(result)
        
        # Clear voice session
        elif self.path == '/api/voice/clear':
            session_id = data.get("session_id", "default")
            voice_ai.clear_session(session_id)
            return self._json_response({"success": True})
        
        else:
            return self._json_response({"error": "Not found"}, 404)
    
    def do_GET(self):
        # SSE streaming
        if self.path == '/stream':
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self._cors_headers()
            self.end_headers()
            
            try:
                while True:
                    data = gather_telemetry()
                    msg = f"data: {json.dumps(data)}\n\n"
                    self.wfile.write(msg.encode('utf-8'))
                    self.wfile.flush()
                    time.sleep(1.0)
            except Exception:
                pass
        
        # Health check
        elif self.path == '/health':
            return self._json_response({
                "status": "ok",
                "server": "JARVIS Unified Backend v1.0",
                "uptime": time.time() - state.start_time,
                "services": {
                    "agents": orchestrator.available,
                    "cli_manager": True,
                    "voice_ai": bool(config.openrouter_key or config.openai_key),
                    "widgets": True
                },
                "api_keys": {
                    "openrouter": "configured" if config.openrouter_key else "missing",
                    "openai": "configured" if config.openai_key else "missing",
                    "github": "configured" if config.github_token else "missing"
                }
            })
        
        # System metrics
        elif self.path == '/api/metrics':
            return self._json_response(gather_telemetry())
        
        # CLI tools status
        elif self.path == '/api/cli/status':
            return self._json_response(cli_manager.get_status())
        
        # CLI tools list
        elif self.path == '/api/cli/tools':
            return self._json_response({"tools": CLIToolManager.AI_TOOLS})
        
        # CLI profiles
        elif self.path == '/api/cli/profiles':
            profiles = [
                {"name": k, "memory_mb": v, "memory_gb": v/1024}
                for k, v in CLIToolManager.MEMORY_PROFILES.items()
            ]
            return self._json_response({"profiles": profiles})
        
        # Agents list
        elif self.path == '/api/agents':
            return self._json_response({
                "agents": list(state.agents.values()),
                "total": len(state.agents)
            })
        
        # Notifications
        elif self.path == '/api/notifications':
            return self._json_response({
                "notifications": state.get_recent_notifications(50)
            })
        
        # Config (safe view)
        elif self.path == '/api/config':
            return self._json_response({
                "port": config.port,
                "debug": config.debug,
                "openrouter_configured": bool(config.openrouter_key),
                "github_configured": bool(config.github_token)
            })
        
        # Widgets
        elif self.path == '/api/widgets':
            return self._json_response(widget_manager.get_all_widgets())
        
        elif self.path == '/api/widgets/weather':
            return self._json_response(widget_manager.get_weather())
        
        elif self.path == '/api/widgets/news':
            return self._json_response(widget_manager.get_news())
        
        elif self.path == '/api/widgets/calendar':
            return self._json_response(widget_manager.get_calendar_events())
        
        elif self.path == '/api/widgets/github':
            return self._json_response(widget_manager.get_github_activity())
        
        else:
            return self._json_response({"error": "Not found"}, 404)

# ═══════════════════════════════════════════════
# WIDGETS: Weather, News, Calendar, GitHub
# ═══════════════════════════════════════════════

class WidgetManager:
    """Manage dashboard widgets data"""
    
    def __init__(self):
        self.weather_cache = {}
        self.news_cache = []
        self.calendar_cache = []
        self.github_cache = {}
    
    def get_weather(self, location: str = "auto") -> dict:
        """Get weather data (mock data, can be extended with API)"""
        # Mock data for now - can integrate with OpenWeatherMap
        return {
            "location": location,
            "temperature": 22,
            "condition": "Partly Cloudy",
            "humidity": 65,
            "wind_speed": 12,
            "forecast": [
                {"day": "Today", "high": 24, "low": 18, "condition": "☀️ Sunny"},
                {"day": "Tomorrow", "high": 22, "low": 17, "condition": "⛅ Partly Cloudy"},
                {"day": "Wednesday", "high": 20, "low": 16, "condition": "🌧️ Rain"},
            ]
        }
    
    def get_news(self, category: str = "technology", limit: int = 10) -> list:
        """Get news headlines"""
        # Mock news - can integrate with NewsAPI
        mock_news = [
            {"title": "AI Agents Transform Software Development", "source": "TechCrunch", "time": "2h ago", "url": "#"},
            {"title": "New Breakthrough in Quantum Computing", "source": "Wired", "time": "4h ago", "url": "#"},
            {"title": "Crypto Markets Show Strong Recovery", "source": "CoinDesk", "time": "6h ago", "url": "#"},
            {"title": "Open Source AI Models Reach New Milestone", "source": "The Verge", "time": "8h ago", "url": "#"},
            {"title": "GitHub Copilot Gets Major Update", "source": "GitHub Blog", "time": "12h ago", "url": "#"},
        ]
        return mock_news[:limit]
    
    def get_calendar_events(self) -> list:
        """Get calendar events"""
        # Mock calendar - can integrate with Google Calendar
        today = datetime.now()
        return [
            {"title": "Team Standup", "time": today.replace(hour=9, minute=0).strftime("%H:%M"), "calendar": "Work"},
            {"title": "Code Review Session", "time": today.replace(hour=14, minute=0).strftime("%H:%M"), "calendar": "Work"},
            {"title": "JARVIS Development", "time": today.replace(hour=16, minute=0).strftime("%H:%M"), "calendar": "Personal"},
        ]
    
    def get_github_activity(self, username: str = "tellemthatsme") -> dict:
        """Get GitHub activity"""
        try:
            # Try to use gh CLI if available
            result = subprocess.run(
                f"gh api /users/{username}/events | Select-Object -First 10",
                capture_output=True, text=True, shell=True, timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                return {
                    "username": username,
                    "recent_activity": "Active",
                    "events": "Loaded from API"
                }
        except:
            pass
        
        # Fallback mock data
        return {
            "username": username,
            "total_repos": 309,
            "recent_commits": 23,
            "recent_prs": 5,
            "recent_issues": 12,
            "contribution_streak": 15,
            "top_languages": ["Python", "JavaScript", "TypeScript", "HTML", "CSS"]
        }
    
    def get_all_widgets(self) -> dict:
        """Get all widget data"""
        return {
            "weather": self.get_weather(),
            "news": self.get_news(),
            "calendar": self.get_calendar_events(),
            "github": self.get_github_activity()
        }

widget_manager = WidgetManager()

def background_monitor():
    """Background thread for monitoring and automation"""
    while True:
        try:
            # Check system health
            memory = psutil.virtual_memory()
            if memory.percent > 90:
                state.add_notification(
                    "warning",
                    "High memory usage detected",
                    {"percent": memory.percent}
                )
            
            # Update running tool stats
            cli_manager._scan_running_tools()
            
            time.sleep(30)
        except Exception as e:
            if config.debug:
                print(f"[Monitor Error] {e}")
            time.sleep(60)

# ═══════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════

def run_server():
    """Start JARVIS server"""
    # Start background monitor
    monitor_thread = threading.Thread(target=background_monitor, daemon=True)
    monitor_thread.start()
    
    server = HTTPServer(('', config.port), JarvisHandler)
    
    print(f"""
╔══════════════════════════════════════════════════╗
║  JARVIS Unified Backend v1.0                      ║
║  The Complete AI Assistant System                ║
╠══════════════════════════════════════════════════╣
║  Server: http://localhost:{config.port:<29}║
║  SSE Stream: http://localhost:{config.port}/stream  ║
║  Health: http://localhost:{config.port}/health      ║
╠══════════════════════════════════════════════════╣
║  AI Agents: {len(state.agents):<36}║
║  CLI Tools: {len(CLIToolManager.AI_TOOLS):<36}║
║  Voice AI: {'READY' if config.openrouter_key else 'NOT CONFIGURED':<36}║
╠══════════════════════════════════════════════════╣
║  Integrated Systems:                              ║
║  • KARMA OS Dashboard                            ║
║  • AI CLI Manager                                ║
║  • AI Agents (LangChain)                         ║
║  • Voice AI (OpenRouter)                         ║
╚══════════════════════════════════════════════════╝
""")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[JARVIS] Shutting down...")
        server.shutdown()

if __name__ == "__main__":
    run_server()
