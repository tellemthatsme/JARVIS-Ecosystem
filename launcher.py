"""
JARVIS Unified Launcher
Starts all subsystems: voice, personas, browser, RAG, orchestration.
"""
import asyncio
import json
import os
import sys
from datetime import datetime


BANNER = """
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║   ██████╗ ██████╗  █████╗ ███╗   ███╗██████╗ ██╗     ██╗ ║
║  ██╔════╝ ██╔══██╗██╔══██╗████╗ ████║██╔══██╗██║     ██║ ║
║  ██║  ███╗██████╔╝███████║██╔████╔██║██████╔╝██║     ██║ ║
║  ██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║██╔═══╝ ██║     ██║ ║
║  ╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║██║     ███████╗██║ ║
║   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝     ╚══════╝╚═╝ ║
║                                                          ║
║         AI Assistant — Voice + Desktop + RAG             ║
║              Multi-Agent Orchestration                     ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
"""


async def main():
    print(BANNER)
    print(f"[JARVIS] Starting at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Load config
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    with open(config_path, "r") as f:
        config = json.load(f)

    print("[1/6] Loading core system...")
    from jarvis_core import JarvisCore
    jarvis = JarvisCore(config_path)
    await jarvis.initialize()

    print("[2/6] Initializing voice pipeline...")
    from voice_pipeline import VoicePipeline
    voice = VoicePipeline(config.get("voice", {}))
    voice.on_speech = jarvis.process_command

    print("[3/6] Loading persona system...")
    from persona_system import PersonaSystem
    personas = PersonaSystem()
    personas.load_state()

    print("[4/6] Initializing RAG memory...")
    from rag_memory import RAGMemory
    memory = RAGMemory(config.get("rag", {}))
    await memory.initialize()

    print("[5/6] Setting up browser control...")
    from browser_control import BrowserController, DesktopController
    browser = BrowserController(headless=config.get("browser", {}).get("headless", True))
    await browser.start()
    desktop = DesktopController()

    print("[6/6] Initializing multi-agent orchestrator...")
    from multi_agent_orchestrator import MultiAgentOrchestrator
    orchestrator = MultiAgentOrchestrator()
    orchestrator.load_state()

    print()
    print("=" * 60)
    print(f"[JARVIS] All systems online")
    print(f"[JARVIS] Persona: {personas.current_persona.name}")
    print(f"[JARVIS] Greeting: {personas.get_greeting()}")
    print(f"[JARVIS] Agents: {', '.join(jarvis.agents.keys())}")
    print(f"[JARVIS] Memory: {await memory.count()} entries")
    print(f"[JARVIS] Voice: {'Ready' if voice else 'Disabled'}")
    print("=" * 60)
    print()

    # Main loop
    while True:
        try:
            cmd = input("[JARVIS] > ").strip()
            if not cmd:
                continue
            if cmd.lower() in ["exit", "quit", "shutdown", "goodbye"]:
                print("[JARVIS] Shutting down...")
                break

            # Special commands
            if cmd.lower() == "status":
                print(json.dumps(jarvis.get_status(), indent=2))
                continue
            if cmd.lower() == "persona":
                print(json.dumps(personas.get_status(), indent=2))
                continue
            if cmd.lower() == "orchestrator":
                print(json.dumps(orchestrator.get_status(), indent=2))
                continue
            if cmd.lower() == "system":
                print(json.dumps(desktop.get_system_info(), indent=2))
                continue
            if cmd.lower().startswith("persona "):
                name = cmd.split(" ", 1)[1]
                if personas.switch_persona(name):
                    print(f"[JARVIS] Switched to {name}")
                else:
                    print(f"[JARVIS] Unknown persona: {name}. Available: {list(personas.personas.keys())}")
                continue

            # Process through orchestrator
            result = await orchestrator.execute_command(cmd)
            print(f"\n[{result['assigned_to']}] {result['result']}")
            print(f"Task ID: {result['task_id']}, Duration: {result['duration']:.1f}s\n")

        except KeyboardInterrupt:
            print("\n[JARVIS] Interrupted. Saving state...")
            break

    # Cleanup
    print("[JARVIS] Saving state...")
    personas.save_state()
    orchestrator.save_state()
    await memory.export()
    await browser.stop()
    print("[JARVIS] Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())
