"""
JARVIS v4.0 Refactored - New Entry Point
Uses Brain controller with EventBus architecture
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def main():
    """Main entry point for refactored JARVIS"""
    from core import Brain, Config
    
    print("""
░░░░░░░░░░░░░░░░░░░░░░░░░░
░░   J.A.R.V.I.S  v4.0  ░░
░░  Just A Rather Very   ░░
░░   Intelligent System  ░░
░░░░░░░░░░░░░░░░░░░░░░░░░░
    """)
    
    logger.info("Starting JARVIS v4.0 Refactored...")
    
    # Get configuration
    config = Config()
    
    # Initialize Brain
    brain = Brain(config)
    await brain.initialize()
    
    logger.info("JARVIS v4.0 initialized")
    
    # Simple interactive loop
    print("\nJARVIS v4.0 Ready. Type 'quit' to exit.\n")
    
    try:
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("Shutting down JARVIS...")
                    break
                
                # Process input through Brain
                response = await brain.process_input(user_input, source="cli")
                print(f"JARVIS: {response}\n")
            
            except KeyboardInterrupt:
                print("\nShutting down...")
                break
            except Exception as e:
                logger.error(f"Error: {e}")
                print(f"Error: {e}")
    
    finally:
        await brain.shutdown()
        logger.info("JARVIS shutdown complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nJARVIS stopped.")
