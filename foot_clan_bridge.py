import requests
from loguru import logger

class FootClanBridge:
    """
    Bridge connecting J.A.R.V.I.S. (Frontend Orchestrator) to the 
    Unified Agent System / Foot Clan (Backend FastAPI server).
    """
    def __init__(self, backend_url="http://localhost:8000/api/execute"):
        self.backend_url = backend_url
        logger.info(f"Initializing Foot Clan Bridge -> {self.backend_url}")

    def delegate_task(self, agent_name, task_prompt):
        """
        Sends a task to a specific agent in the Unified Agent System.
        """
        logger.info(f"Delegating task to Foot Clan Agent [{agent_name}]: {task_prompt}")
        
        payload = {
            "agent_id": agent_name,
            "task": task_prompt
        }
        
        try:
            # Send the request to the UAS backend
            response = requests.post(self.backend_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Foot Clan [{agent_name}] responded successfully.")
                return f"Task completed by {agent_name}. Output: {data.get('result', 'No result provided.')}"
            else:
                logger.error(f"Foot Clan returned status {response.status_code}")
                return f"Failed to delegate to {agent_name}. Backend returned error {response.status_code}."
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to Foot Clan backend: {e}")
            return "Could not reach the Unified Agent System backend. Ensure the server is running."

    def deploy_project(self, project_path):
        """
        Specific bridge function to trigger the DeploymentAgent (e.g., Vercel).
        """
        return self.delegate_task("deployment_01", f"Deploy the project at {project_path} to Vercel")

    def create_linear_task(self, title, description):
        """
        Specific bridge function to trigger the SaaS LinearAgent.
        """
        prompt = f"Create a Linear task. Title: '{title}'. Description: '{description}'"
        return self.delegate_task("linear_01", prompt)

if __name__ == "__main__":
    bridge = FootClanBridge()
    # Mock usage:
    # print(bridge.create_linear_task("Fix Voice Latency", "Investigate STT buffer delays."))
