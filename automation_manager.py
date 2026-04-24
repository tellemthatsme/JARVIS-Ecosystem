import os
import time
import asyncio
import json
import base64
import pyautogui
from playwright.async_api import async_playwright
from typing import Dict, List, Optional, Any
from datetime import datetime

class BrowserManager:
    """Advanced Browser Automation using Playwright."""
    
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        
    async def start(self, headless: bool = False):
        if not self.playwright:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=headless)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
            print("[BROWSER] Started Playwright Chromium.")

    async def stop(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        print("[BROWSER] Stopped Playwright.")

    async def navigate(self, url: str):
        if not self.page: await self.start()
        print(f"[BROWSER] Navigating to {url}...")
        await self.page.goto(url)
        await self.page.wait_for_load_state("networkidle")

    async def search_google(self, query: str) -> List[Dict]:
        """Search Google and return top results."""
        if not self.page: await self.start()
        url = f"https://www.google.com/search?q={urllib.parse.quote(query)}" if 'urllib' in globals() else f"https://www.google.com/search?q={query.replace(' ', '+')}"
        await self.navigate(url)
        
        results = []
        # Basic extraction logic for Google search results
        elements = await self.page.query_selector_all("div.g")
        for el in elements[:5]:
            title_el = await el.query_selector("h3")
            link_el = await el.query_selector("a")
            if title_el and link_el:
                title = await title_el.inner_text()
                href = await link_el.get_attribute("href")
                results.append({"title": title, "link": href})
        
        return results

    async def get_page_content(self) -> str:
        """Extract main text content from the current page."""
        if not self.page: return "No page loaded."
        return await self.page.evaluate("document.body.innerText")

    async def take_screenshot(self, path: str = "screenshot_browser.png"):
        if not self.page: return False
        await self.page.screenshot(path=path)
        print(f"[BROWSER] Screenshot saved to {path}")
        return path

class ComputerManager:
    """Advanced Computer Control using PyAutoGUI."""
    
    def __init__(self):
        # Configure PyAutoGUI safety features
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.5

    def move_and_click(self, x: int, y: int):
        print(f"[COMPUTER] Clicking at ({x}, {y})...")
        pyautogui.click(x, y)

    def type_text(self, text: str, press_enter: bool = True):
        print(f"[COMPUTER] Typing: {text}...")
        pyautogui.write(text, interval=0.1)
        if press_enter:
            pyautogui.press('enter')

    def press_key(self, key: str):
        print(f"[COMPUTER] Pressing key: {key}...")
        pyautogui.press(key)

    def take_screenshot(self, path: str = "screenshot_desktop.png"):
        print(f"[COMPUTER] Taking desktop screenshot...")
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        return path

    def get_screen_size(self):
        return pyautogui.size()

class AutomationController:
    """Orchestrates Browser and Computer automation for JARVIS."""
    
    def __init__(self):
        self.browser = BrowserManager()
        self.computer = ComputerManager()

    async def handle_complex_request(self, intent: str, params: Dict) -> str:
        """Process high-level automation requests."""
        if intent == "search_and_summarize":
            query = params.get("query")
            results = await self.browser.search_google(query)
            if not results: return "I couldn't find any results for that."
            
            # Go to the first result and summarize
            first_link = results[0]["link"]
            await self.browser.navigate(first_link)
            content = await self.browser.get_page_content()
            return f"I found several results. The top one is {results[0]['title']}. Here is a brief summary of the page: {content[:500]}..."

        elif intent == "desktop_action":
            action = params.get("action")
            if action == "screenshot":
                path = self.computer.take_screenshot()
                return f"I've taken a screenshot of your desktop and saved it to {path}."
            elif action == "type":
                text = params.get("text")
                self.computer.type_text(text)
                return f"I've typed '{text}' on your screen."
        
        return "I'm not sure how to perform that specific automation yet."

# Singleton instance
automation_controller = AutomationController()
