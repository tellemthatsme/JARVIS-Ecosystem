import pyautogui
from loguru import logger
import time
import os

def test_desktop_hands():
    logger.info("=== Testing J.A.R.V.I.S. Desktop Control ===")
    
    # 1. Take a screenshot
    try:
        if not os.path.exists("jarvis/content_output"):
            os.makedirs("jarvis/content_output")
        
        screenshot_path = "jarvis/content_output/vision_test.png"
        pyautogui.screenshot(screenshot_path)
        logger.success(f"Vision test successful. Screenshot saved to {screenshot_path}")
    except Exception as e:
        logger.error(f"Vision test failed: {e}")

    # 2. Get mouse position
    pos = pyautogui.position()
    logger.info(f"Mouse currently at: {pos}")

    # 3. Safe check: Move mouse 50 pixels (Visual verification for user)
    logger.info("Moving mouse slightly to verify control... (3s delay)")
    time.sleep(3)
    pyautogui.moveRel(50, 50, duration=1)
    logger.success("Desktop hands are operational.")

if __name__ == "__main__":
    test_desktop_hands()
