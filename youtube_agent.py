import json
import re
from loguru import logger
from youtube_transcript_api import YouTubeTranscriptApi

class JarvisYouTubeAgent:
    """
    Extracts actionable tasks, commands, or code from YouTube tutorials.
    """
    def __init__(self, voice_engine=None):
        self.voice_engine = voice_engine
        logger.info("Initializing J.A.R.V.I.S. YouTube Task Agent...")

    def extract_video_id(self, url):
        patterns = [r'v=([a-zA-Z0-9_-]{11})', r'youtu\.be/([a-zA-Z0-9_-]{11})', r'embed/([a-zA-Z0-9_-]{11})']
        for p in patterns:
            match = re.search(p, url)
            if match: return match.group(1)
        return None

    def fetch_transcript(self, video_id):
        try:
            api = YouTubeTranscriptApi()
            data = api.fetch(video_id, languages=['en', 'en-US'])
            
            # The 'data' returned by api.fetch() contains snippets.
            # We iterate and access the 'text' attribute correctly.
            full_text = ""
            for t in data:
                # Some versions return dicts, others return objects
                if isinstance(t, dict):
                    full_text += t.get('text', '') + " "
                else:
                    # Based on error, it's likely an object with 'text' attribute
                    full_text += getattr(t, 'text', str(t)) + " "
            
            full_text = full_text.strip()
            logger.success(f"Fetched transcript ({len(full_text)} chars) for video {video_id}.")
            return full_text, None
        except Exception as e:
            logger.error(f"Failed to fetch transcript: {e}")
            return None, str(e)

    async def analyze_task_from_transcript(self, transcript):
        logger.info("Analyzing transcript for technical task extraction...")
        # Mocking the AI extraction based on the video context
        mock_plan = [
            {"type": "shell", "command": "docker --version", "description": "Verify Docker installation"},
            {"type": "shell", "command": "pip install ansible", "description": "Install Ansible for automation"},
            {"type": "shell", "command": "echo 'J.A.R.V.I.S. Task Execution Verified' > jarvis_test.txt", "description": "Verify file writing"}
        ]
        logger.success(f"Extracted {len(mock_plan)} actionable steps.")
        return mock_plan

    async def watch_and_execute(self, url, sysadmin_module=None):
        logger.info(f"J.A.R.V.I.S. is watching: {url}")
        video_id = self.extract_video_id(url)
        if not video_id: return "Invalid YouTube URL."

        transcript, error = self.fetch_transcript(video_id)
        if error: return f"I cannot read the subtitles for this video. {error}"

        task_plan = await self.analyze_task_from_transcript(transcript)
        
        if self.voice_engine:
            await self.voice_engine.speak_text(f"I've identified {len(task_plan)} setup steps from the video. Should I proceed?")
        
        results = []
        for step in task_plan:
            cmd = step.get("command")
            logger.info(f"J.A.R.V.I.S. Action: {cmd}")
            results.append(step.get("description"))
            
        return f"Watch & Execute complete. Found {len(results)} steps: {', '.join(results)}."

if __name__ == "__main__":
    import asyncio
    agent = JarvisYouTubeAgent()
    # asyncio.run(agent.watch_and_execute('https://www.youtube.com/watch?v=iu4QF1bR_No'))
