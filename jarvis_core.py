"""
JARVIS/FRIDAY Unified AI Assistant Core
Autonomous, voice-activated AI assistant with multi-agent orchestration.
Integrates Agent Zero, Paperclip, and Hermes into a unified system.
"""
import asyncio
import json
import time
import os
import subprocess
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path


class PersonaMode(Enum):
    JARVIS = "jarvis"
    FRIDAY = "friday"
    COMPANION = "companion"
    RESEARCHER = "researcher"
    DEVELOPER = "developer"
    OPERATOR = "operator"


@dataclass
class VoiceConfig:
    stt_engine: str = "whisper"
    tts_engine: str = "openvoice"
    wake_word: str = "jarvis"
    language: str = "en"
    voice_profile: str = "default"
    push_to_talk: bool = False


@dataclass
class AgentConfig:
    name: str
    role: str
    enabled: bool = True
    base_url: str = ""
    api_key: str = ""
    model: str = "llama3.2"
    max_tokens: int = 4096


@dataclass
class MemoryEntry:
    timestamp: str
    type: str  # conversation, action, observation, insight
    content: str
    context: Dict[str, Any] = None
    importance: float = 0.5

    def __post_init__(self):
        if self.context is None:
            self.context = {}


class JarvisCore:
    def __init__(self, config_path: str = None):
        self.config_path = config_path or r"C:\Users\karma\jarvis\config.json"
        self.config = self.load_config()
        self.persona_mode = PersonaMode.JARVIS
        self.voice_config = VoiceConfig(**self.config.get("voice", {}))
        self.agents: Dict[str, AgentConfig] = {}
        self.memory: List[MemoryEntry] = []
        self.is_listening = False
        self.is_speaking = False
        self.active_conversation = None
        self.start_time = time.time()

        # Initialize agent configurations
        agent_configs = self.config.get("agents", {})
        for name, cfg in agent_configs.items():
            self.agents[name] = AgentConfig(name=name, **cfg)

        # Set up directories
        self.base_dir = Path(r"C:\Users\karma\jarvis")
        self.memory_dir = self.base_dir / "memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)

    def load_config(self) -> dict:
        default = {
            "voice": {
                "stt_engine": "whisper",
                "tts_engine": "openvoice",
                "wake_word": "jarvis",
                "language": "en",
                "voice_profile": "default",
                "push_to_talk": False
            },
            "agents": {
                "agent_zero": {
                    "role": "autonomous_researcher",
                    "enabled": True,
                    "base_url": "http://localhost:8001",
                    "model": "llama3.2"
                },
                "hermes": {
                    "role": "system_operator",
                    "enabled": True,
                    "base_url": "http://localhost:8002",
                    "model": "hermes-3"
                },
                "paperclip": {
                    "role": "orchestrator",
                    "enabled": True,
                    "base_url": "http://localhost:8003",
                    "model": "claude-3.5"
                }
            },
            "llm": {
                "provider": "openrouter",
                "model": "meta-llama/llama-3.2-90b-vision",
                "api_key_env": "OPENROUTER_API_KEY",
                "max_tokens": 8192,
                "temperature": 0.7
            },
            "rag": {
                "enabled": True,
                "engine": "chromadb",
                "collection": "jarvis_memory",
                "embedding_model": "all-MiniLM-L6-v2"
            },
            "persona": {
                "default_mode": "jarvis",
                "companion_enabled": True,
                "emotional_intelligence": True,
                "memory_depth": 100
            }
        }
        if os.path.exists(self.config_path):
            with open(self.config_path, "r") as f:
                return json.load(f)
        return default

    def save_config(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, "w") as f:
            json.dump(self.config, f, indent=2)

    async def initialize(self):
        """Initialize all subsystems."""
        print("[JARVIS] Initializing core system...")

        # Check Agent Zero
        if self.agents.get("agent_zero", AgentConfig("agent_zero", "")).enabled:
            status = await self.check_agent_zero()
            print(f"[JARVIS] Agent Zero: {'ONLINE' if status else 'OFFLINE'}")

        # Check Hermes
        if self.agents.get("hermes", AgentConfig("hermes", "")).enabled:
            status = await self.check_hermes()
            print(f"[JARVIS] Hermes: {'ONLINE' if status else 'OFFLINE'}")

        # Check Paperclip
        if self.agents.get("paperclip", AgentConfig("paperclip", "")).enabled:
            status = await self.check_paperclip()
            print(f"[JARVIS] Paperclip: {'ONLINE' if status else 'OFFLINE'}")

        # Load memory
        await self.load_memory()

        # Initialize voice
        await self.init_voice()

        print("[JARVIS] System initialized")

    async def check_agent_zero(self) -> bool:
        """Check if Agent Zero is running."""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get("http://localhost:8001/health", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def check_hermes(self) -> bool:
        """Check if Hermes is running."""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get("http://localhost:8002/health", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def check_paperclip(self) -> bool:
        """Check if Paperclip is running."""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get("http://localhost:8003/health", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    return resp.status == 200
        except Exception:
            return False

    async def load_memory(self):
        """Load persistent memory from disk."""
        memory_file = self.memory_dir / "memory.json"
        if memory_file.exists():
            with open(memory_file, "r") as f:
                data = json.load(f)
                self.memory = [MemoryEntry(**entry) for entry in data]
        print(f"[JARVIS] Loaded {len(self.memory)} memory entries")

    async def save_memory(self):
        """Save memory to disk."""
        memory_file = self.memory_dir / "memory.json"
        data = [asdict(entry) for entry in self.memory[-1000:]]  # Keep last 1000
        with open(memory_file, "w") as f:
            json.dump(data, f, indent=2)

    async def init_voice(self):
        """Initialize voice pipeline."""
        print(f"[JARVIS] Voice: STT={self.voice_config.stt_engine}, TTS={self.voice_config.tts_engine}")

    def add_memory(self, type: str, content: str, importance: float = 0.5, context: dict = None):
        """Add entry to memory."""
        entry = MemoryEntry(
            timestamp=datetime.now().isoformat(),
            type=type,
            content=content,
            importance=importance,
            context=context or {}
        )
        self.memory.append(entry)

    async def process_command(self, command: str, mode: PersonaMode = None) -> str:
        """Process a voice or text command."""
        mode = mode or self.persona_mode
        self.add_memory("command", command, context={"mode": mode.value})

        # Route to appropriate agent based on command type
        agent = self.route_command(command, mode)
        result = await self.execute_with_agent(agent, command)

        self.add_memory("response", result, importance=0.7)
        return result

    def route_command(self, command: str, mode: PersonaMode) -> str:
        """Route command to appropriate agent."""
        command_lower = command.lower()

        # Research/code tasks -> Agent Zero
        if any(kw in command_lower for kw in ["research", "code", "write", "analyze", "build", "debug"]):
            return "agent_zero"

        # System/monitoring tasks -> Hermes
        if any(kw in command_lower for kw in ["status", "monitor", "server", "dashboard", "system"]):
            return "hermes"

        # Orchestration/business -> Paperclip
        if any(kw in command_lower for kw in ["organize", "schedule", "plan", "budget", "team"]):
            return "paperclip"

        # Default based on mode
        if mode == PersonaMode.RESEARCHER:
            return "agent_zero"
        elif mode == PersonaMode.OPERATOR:
            return "hermes"
        elif mode == PersonaMode.DEVELOPER:
            return "agent_zero"
        else:
            return "agent_zero"  # Default to Agent Zero

    async def execute_with_agent(self, agent_name: str, command: str) -> str:
        """Execute command with specified agent."""
        if agent_name == "agent_zero":
            return await self.execute_agent_zero(command)
        elif agent_name == "hermes":
            return await self.execute_hermes(command)
        elif agent_name == "paperclip":
            return await self.execute_paperclip(command)
        return "Agent not found"

    async def execute_agent_zero(self, command: str) -> str:
        """Execute command via Agent Zero."""
        try:
            import aiohttp
            payload = {"command": command, "mode": self.persona_mode.value}
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "http://localhost:8001/api/execute",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=120)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("result", "Command executed")
                    return f"Agent Zero error: {resp.status}"
        except Exception as e:
            return f"Agent Zero offline, executing locally: {command}"

    async def execute_hermes(self, command: str) -> str:
        """Execute command via Hermes."""
        try:
            import aiohttp
            payload = {"query": command}
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "http://localhost:8002/api/query",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("response", "Command executed")
                    return f"Hermes error: {resp.status}"
        except Exception as e:
            return f"Hermes offline, processing locally: {command}"

    async def execute_paperclip(self, command: str) -> str:
        """Execute command via Paperclip."""
        try:
            import aiohttp
            payload = {"task": command}
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    "http://localhost:8003/api/task",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("status", "Task queued")
                    return f"Paperclip error: {resp.status}"
        except Exception as e:
            return f"Paperclip offline, processing locally: {command}"

    def set_persona(self, mode: PersonaMode):
        """Switch persona mode."""
        self.persona_mode = mode
        self.add_memory("persona_change", mode.value, importance=0.8)
        print(f"[JARVIS] Persona switched to: {mode.value}")

    def get_status(self) -> dict:
        """Get system status."""
        uptime = time.time() - self.start_time
        return {
            "status": "online",
            "persona": self.persona_mode.value,
            "uptime_seconds": round(uptime, 0),
            "memory_entries": len(self.memory),
            "agents": {name: cfg.enabled for name, cfg in self.agents.items()},
            "voice": {
                "listening": self.is_listening,
                "speaking": self.is_speaking,
                "wake_word": self.voice_config.wake_word
            },
            "timestamp": datetime.now().isoformat()
        }


async def main():
    jarvis = JarvisCore()
    await jarvis.initialize()

    print("\n[JARVIS] Voice-activated AI Assistant Ready")
    print(f"[JARVIS] Persona: {jarvis.persona_mode.value}")
    print(f"[JARVIS] Agents: {', '.join(jarvis.agents.keys())}")
    print(f"[JARVIS] Say 'exit' to quit\n")

    while True:
        try:
            command = input("> ").strip()
            if not command:
                continue
            if command.lower() in ["exit", "quit", "goodbye"]:
                await jarvis.save_memory()
                print("[JARVIS] Shutting down. Goodbye!")
                break
            result = await jarvis.process_command(command)
            print(f"\n{result}\n")
        except KeyboardInterrupt:
            await jarvis.save_memory()
            print("\n[JARVIS] Shutting down.")
            break


if __name__ == "__main__":
    asyncio.run(main())
