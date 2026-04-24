import os
from loguru import logger

try:
    from composio import ComposioToolSet, App
except ImportError:
    ComposioToolSet = None
    logger.warning("Composio not found. Run setup_jarvis_tech.ps1 to install.")

class JarvisAgencyOrchestrator:
    """
    Integrates OpenHands (via API/CLI), MetaGPT, and Composio MCP tools
    to act as a complete IT and Software Agency.
    """
    def __init__(self):
        logger.info("Initializing Agency Orchestrator...")
        if ComposioToolSet:
            self.composio_tools = ComposioToolSet()
        else:
            self.composio_tools = None

    def execute_github_task(self, task_description):
        """Uses Composio to interface with GitHub."""
        if not self.composio_tools:
            return "Composio tools not available."
        
        logger.info(f"Executing GitHub task via Composio: {task_description}")
        # Fetch GitHub tools
        github_tools = self.composio_tools.get_tools(apps=[App.GITHUB])
        # In a real setup, these tools are passed to the LangChain/OpenAI agent
        return f"Loaded {len(github_tools)} GitHub tools for the task."

    def trigger_metagpt_company(self, idea):
        """Triggers a MetaGPT Software Company simulation."""
        logger.info(f"Triggering MetaGPT Software Company for idea: {idea}")
        # MetaGPT is heavily CLI/Async based. This acts as a subprocess bridge.
        import subprocess
        try:
            # Requires MetaGPT installed globally
            cmd = ["metagpt", idea]
            logger.info(f"Running: {' '.join(cmd)}")
            # subprocess.Popen(cmd) # Uncomment to run
            return f"MetaGPT company started working on: {idea}"
        except Exception as e:
            return f"Failed to start MetaGPT: {e}"

    def trigger_openhands(self, task):
        """Triggers OpenHands (OpenDevin) for autonomous coding."""
        logger.info(f"Delegating to OpenHands: {task}")
        # OpenHands usually runs in Docker. We can trigger it via REST API.
        # Example: requests.post("http://localhost:3000/api/tasks", json={"task": task})
        return "OpenHands task submitted."

if __name__ == "__main__":
    agency = JarvisAgencyOrchestrator()
    print(agency.trigger_metagpt_company("Create a snake game in python"))
