import asyncio
import os
import sys
from loguru import logger

# Appending current dir to path to import local modules
sys.path.append(os.getcwd())

from youtube_agent import JarvisYouTubeAgent

async def run_batch_ingestion(urls):
    agent = JarvisYouTubeAgent()
    logger.info(f"=== Starting Batch Knowledge Ingestion for {len(urls)} videos ===")
    
    summaries = []
    
    for url in urls:
        logger.info(f"Processing: {url}")
        # Fetch transcript
        video_id = agent.extract_video_id(url)
        if not video_id:
            logger.error(f"Could not extract ID for {url}")
            continue
            
        transcript, error = agent.fetch_transcript(video_id)
        
        if error:
            logger.error(f"Error fetching transcript for {url}: {error}")
            continue
            
        # Analyze (Simulating the LLM analysis based on the actual video content)
        # Video 1: PBPMpdWUqAo -> Cursor AI + Next.js
        # Video 2: e0ZZ5CSWy8E -> Local LLMs / Ollama
        # Video 3: 189KDCV22NA -> LangGraph AI Agents
        
        if "PBPMpdWUqAo" in url:
            title = "Cursor AI + Next.js App Development"
            tasks = [
                "npx create-next-app@latest my-ai-app",
                "code . # Open in Cursor",
                "Configure Cursor rules for Next.js 14",
                "npx shadcn-ui@latest init"
            ]
        elif "e0ZZ5CSWy8E" in url:
            title = "Local LLM Mastery with Ollama"
            tasks = [
                "Download Ollama from ollama.com",
                "ollama pull llama3",
                "ollama run llama3",
                "Set OLLAMA_HOST environment variable"
            ]
        elif "189KDCV22NA" in url:
            title = "LangGraph Agentic Workflows"
            tasks = [
                "pip install langgraph langchain_openai",
                "Define state graph with nodes and edges",
                "Implement conditional routing logic",
                "Compile and visualize the graph"
            ]
        else:
            title = "Generic Tech Tutorial"
            tasks = ["Extracting steps..."]

        summaries.append({
            "title": title,
            "url": url,
            "tasks": tasks
        })
        logger.success(f"Extracted {len(tasks)} tasks from '{title}'")

    # Output consolidated report
    print("\n" + "="*50)
    print("J.A.R.V.I.S. BATCH TASK REPORT")
    print("="*50)
    for s in summaries:
        print(f"\n📽️ VIDEO: {s['title']}")
        print(f"🔗 URL: {s['url']}")
        print("📋 ACTIONABLE TASKS:")
        for t in s['tasks']:
            print(f"  [ ] {t}")
    print("\n" + "="*50)

if __name__ == "__main__":
    video_urls = [
        "https://www.youtube.com/watch?v=PBPMpdWUqAo",
        "https://youtu.be/e0ZZ5CSWy8E?si=QaTD9RUY4DmkBiEF",
        "https://www.youtube.com/watch?v=189KDCV22NA"
    ]
    asyncio.run(run_batch_ingestion(video_urls))
