import asyncio
import sys
import os
from loguru import logger

# Add current dir to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cognitive_router import CognitiveRouter

async def main():
    logger.info("==================================================")
    logger.info("    J.A.R.V.I.S. Core System Initialization       ")
    logger.info("==================================================")
    
    try:
        router = CognitiveRouter()
        logger.success("Cognitive Router Online.")
    except Exception as e:
        logger.error(f"Failed to initialize Cognitive Router: {e}")
        return

    # Announce startup
    startup_msg = "All systems online. J.A.R.V.I.S. is ready for your commands, Commander."
    logger.info(startup_msg)
    if hasattr(router, 'voice_engine') and router.voice_engine:
        await router.voice_engine.speak_text(startup_msg)

    print("\n" + "="*50)
    print("J.A.R.V.I.S. Terminal Interface Active.")
    print("Type your command below, or type 'exit' to shutdown.")
    print("="*50 + "\n")

    while True:
        try:
            user_input = input("\nCommander > ")
            if user_input.lower() in ['exit', 'quit', 'shutdown']:
                shutdown_msg = "Shutting down systems. Goodbye."
                logger.info(shutdown_msg)
                if hasattr(router, 'voice_engine') and router.voice_engine:
                    await router.voice_engine.speak_text(shutdown_msg)
                break
                
            if not user_input.strip():
                continue
                
            logger.info("Processing input...")
            response = await router.process_command(user_input)
            
            print(f"\nJ.A.R.V.I.S. > {response}")
            
            # Speak response
            if hasattr(router, 'voice_engine') and router.voice_engine:
                await router.voice_engine.speak_text(response)
                
        except KeyboardInterrupt:
            logger.info("\nForce quit detected. Shutting down...")
            break
        except Exception as e:
            logger.error(f"Error processing command: {e}")

if __name__ == "__main__":
    asyncio.run(main())
