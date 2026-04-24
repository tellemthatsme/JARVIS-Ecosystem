import asyncio
import sys
import os
from loguru import logger

# Appending current dir to path to import local modules
sys.path.append(os.getcwd())

from langgraph_agent import JarvisAgent

async def test_agent_reasoning():
    logger.info("=== J.A.R.V.I.S. Brain Test: Agentic Reasoning Loop ===")
    
    # Initialize the agent with a lighter 1.5b model for memory stability
    jarvis = JarvisAgent(model_name="huihui_ai/qwen2.5-coder-abliterate:1.5b")
    
    # Test prompt: A multi-step task requiring reasoning
    prompt = (
        "Identify the current Python version and list installed packages related to 'ai'. "
        "Summarize your findings and say 'DONE' when finished."
    )
    
    logger.info(f"User Input: {prompt}")
    
    try:
        result = await jarvis.run(prompt)
        logger.success(f"Brain Test Complete. Result: {result}")
    except Exception as e:
        logger.error(f"Brain Test Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_agent_reasoning())
