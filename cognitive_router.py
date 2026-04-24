import asyncio
from loguru import logger

from .desktop_agent import JarvisDesktopController
from .social_agent import JarvisSocialOrchestrator
from .agent_orchestrator import JarvisAgencyOrchestrator
from .sysadmin import JarvisSysAdmin
from .foot_clan_bridge import FootClanBridge
from .content_pipeline import ContentPipeline
from .teaching_mode import JarvisTeachingMode
from .voice_ai import JarvisVoiceEngine
from .youtube_agent import JarvisYouTubeAgent

class CognitiveRouter:
    """
    The Brain of J.A.R.V.I.S.
    Routes voice intents to specialized sub-agents, Desktop control,
    Sysadmin tasks, the 'Foot Clan' AI Army backend, or the Content Pipeline.
    """
    def __init__(self):
        logger.info("Initializing J.A.R.V.I.S. Cognitive Router with all sub-systems...")
        
        self.voice_engine = JarvisVoiceEngine()
        self.desktop = JarvisDesktopController(llm_client=None)
        self.social = JarvisSocialOrchestrator()
        self.agency = JarvisAgencyOrchestrator()
        self.sysadmin = JarvisSysAdmin()
        self.foot_clan = FootClanBridge()
        self.content_pipeline = ContentPipeline()
        self.teaching = JarvisTeachingMode(self.voice_engine)
        self.youtube = JarvisYouTubeAgent(self.voice_engine)
        
    async def process_command(self, text_input):
        """Analyzes STT text and triggers the right agent/workflow."""
        logger.info(f"Processing command: {text_input}")
        
        cmd = text_input.lower()
        
        # 0. YouTube Task Execution
        if "watch this video" in cmd or "youtube" in cmd:
            # Extract URL from speech
            import re
            url_match = re.search(r'(https?://[^\s]+)', text_input)
            url = url_match.group(1) if url_match else None
            
            if not url:
                return "I heard you mention a video, but I couldn't find a valid link in your command."
            
            await self.voice_engine.speak_text("Analyzing the YouTube tutorial now.")
            return await self.youtube.watch_and_execute(url, self.sysadmin)

        # 0.5 Teaching Mode & Observation
        if "teach me" in cmd or "screen record" in cmd:
            if "stop" in cmd:
                return await self.teaching.stop_teaching()
            else:
                topic = text_input.split("teach me")[-1].strip()
                return await self.teaching.start_teaching(topic if topic else "IT technical tasks")

        # 0.5 Content Agency & Daily News Video
        if "generate" in cmd and ("news" in cmd or "video" in cmd):
            logger.info("Triggering automated content pipeline via voice command...")
            self.content_pipeline.run_daily_pipeline()
            return "Content pipeline activated. I am scraping the news and mixing it with your music library now. The video will be ready for review shortly."

        # 1. Desktop & Web Browsing
        if "open browser" in cmd or "web research" in cmd:
            await self.desktop.run_web_task(text_input)
            return "Executing web research via Playwright."
            
        elif "click" in cmd or "type" in cmd:
            # Fallback to PyAutoGUI for OS-level control
            # Example: self.desktop.execute_os_action({"type": "click", "x": 500, "y": 500})
            return "Desktop UI interaction acknowledged."
            
        # 2. Teaching & Screen Recording
        elif "screen record" in cmd or "teach me" in cmd:
            if "stop" in cmd:
                self.desktop.stop_screen_recording()
                return "Screen recording stopped."
            else:
                self.desktop.start_screen_recording()
                return "Teaching mode activated. Recording started."
                
        # 3. Sysadmin Operations
        elif "system status" in cmd or "health" in cmd:
            return self.sysadmin.get_system_health()
            
        elif "check netdata" in cmd or "alerts" in cmd:
            return self.sysadmin.check_netdata()
            
        elif "run playbook" in cmd or "ansible" in cmd:
            return self.sysadmin.run_ansible_playbook("infrastructure/main.yml")
                
        # 4. Agency & Agent Orchestration
        elif "audit repo" in cmd or "openclaw" in cmd:
            # Simulated OpenClaw / Composio GitHub action
            return self.agency.execute_github_task(text_input)
            
        elif "metagpt" in cmd or "software company" in cmd:
            idea = text_input.split("metagpt")[-1].strip()
            return self.agency.trigger_metagpt_company(idea if idea else "Create a generic utility app.")
            
        elif "openhands" in cmd or "code this" in cmd:
            return self.agency.trigger_openhands(text_input)
            
        elif "post to" in cmd or "social media" in cmd:
            self.social.post_to_socials(text_input)
            return "Content posted to social media platforms."
            
        # 5. The Foot Clan (Unified Agent System)
        elif "deploy" in cmd and "vercel" in cmd:
            return self.foot_clan.deploy_project("./current_project")
            
        elif "create task" in cmd or "linear" in cmd:
            return self.foot_clan.create_linear_task("Voice Command Task", text_input)
            
        elif "foot clan" in cmd:
            # Generic fallback to foot clan backend
            return self.foot_clan.delegate_task("general_agent", text_input)
            
        # Fallback to Local LLM (Conversation)
        else:
            logger.info("General conversation routed to Local LLM.")
            return "I am processing your request through the main cognitive engine."

if __name__ == "__main__":
    router = CognitiveRouter()
    # async test:
    # asyncio.run(router.process_command("J.A.R.V.I.S., check system health"))
