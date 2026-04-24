"""
JARVIS Browser & Computer Control Module
Playwright-based browser automation + desktop control.
Supports navigation, form filling, screenshot, data extraction.
"""
import asyncio
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from pathlib import Path


@dataclass
class BrowserSession:
    id: str
    url: str = "about:blank"
    title: str = ""
    screenshot_path: Optional[str] = None
    created_at: str = ""
    last_activity: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.last_activity:
            self.last_activity = datetime.now().isoformat()


class BrowserController:
    """Playwright-based browser automation."""

    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
        self.sessions: Dict[str, BrowserSession] = {}
        self.screenshots_dir = Path(r"C:\Users\karma\jarvis\screenshots")
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    async def start(self):
        """Initialize browser."""
        try:
            from playwright.async_api import async_playwright
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=["--disable-blink-features=AutomationControlled"]
            )
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            # Anti-detection
            await self.context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            """)
            print("[BROWSER] Chromium launched")
        except ImportError:
            print("[BROWSER] Install: playwright install chromium && pip install playwright")
        except Exception as e:
            print(f"[BROWSER] Error: {e}")

    async def stop(self):
        """Close browser."""
        if self.browser:
            await self.browser.close()
            print("[BROWSER] Closed")

    async def navigate(self, url: str) -> dict:
        """Navigate to URL."""
        if not self.page:
            self.page = await self.context.new_page()

        await self.page.goto(url, wait_until="networkidle", timeout=30000)
        title = await self.page.title()
        return {"url": url, "title": title, "status": "loaded"}

    async def click(self, selector: str) -> dict:
        """Click element."""
        await self.page.click(selector, timeout=5000)
        return {"action": "click", "selector": selector, "status": "ok"}

    async def fill(self, selector: str, text: str) -> dict:
        """Fill form field."""
        await self.page.fill(selector, text, timeout=5000)
        return {"action": "fill", "selector": selector, "text": text[:50]}

    async def extract_text(self, selector: str = "body") -> str:
        """Extract text from page."""
        text = await self.page.inner_text(selector)
        return text[:2000]

    async def extract_links(self) -> List[dict]:
        """Extract all links from page."""
        links = await self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('a')).map(a => ({
                text: a.innerText,
                href: a.href
            })).filter(l => l.href);
        }""")
        return links[:50]

    async def screenshot(self, name: str = None) -> str:
        """Take screenshot."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screen_{name or timestamp}.png"
        path = self.screenshots_dir / filename
        await self.page.screenshot(path=str(path), full_page=True)
        return str(path)

    async def search_google(self, query: str) -> dict:
        """Search Google and extract results."""
        await self.page.goto("https://www.google.com/search", wait_until="networkidle")
        await self.page.fill('textarea[name="q"], input[name="q"]', query)
        await self.page.press('textarea[name="q"], input[name="q"]', "Enter")
        await self.page.wait_for_selector("#search", timeout=10000)

        results = await self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('#search .g')).map(el => ({
                title: el.querySelector('h3')?.innerText || '',
                url: el.querySelector('a')?.href || '',
                snippet: el.querySelector('[data-snc-f], .VwiC3b')?.innerText || ''
            })).filter(r => r.title);
        }""")
        return {"query": query, "results": results[:10]}

    async def execute_js(self, code: str) -> Any:
        """Execute JavaScript on page."""
        return await self.page.evaluate(code)


class DesktopController:
    """Windows desktop automation via pyautogui + subprocess."""

    def __init__(self):
        self.command_history: List[dict] = []
        self.screenshots_dir = Path(r"C:\Users\karma\jarvis\screenshots")
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)

    def run_command(self, command: str, shell: bool = True, timeout: int = 30) -> dict:
        """Run shell command."""
        import subprocess
        start = datetime.now()
        try:
            result = subprocess.run(
                command, shell=shell, capture_output=True, text=True, timeout=timeout
            )
            duration = (datetime.now() - start).total_seconds()
            entry = {
                "command": command,
                "returncode": result.returncode,
                "stdout": result.stdout[:2000],
                "stderr": result.stderr[:500],
                "duration": duration,
                "timestamp": datetime.now().isoformat()
            }
            self.command_history.append(entry)
            return entry
        except subprocess.TimeoutExpired:
            return {"command": command, "error": f"Timeout after {timeout}s", "duration": timeout}
        except Exception as e:
            return {"command": command, "error": str(e)}

    def screenshot_desktop(self, name: str = None) -> str:
        """Take desktop screenshot."""
        try:
            import pyautogui
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"desktop_{name or timestamp}.png"
            path = self.screenshots_dir / filename
            pyautogui.screenshot(str(path))
            return str(path)
        except ImportError:
            return "Install: pip install pyautogui"

    def get_system_info(self) -> dict:
        """Get system information."""
        import platform
        import psutil

        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('C:\\')
        cpu = psutil.cpu_percent(interval=1)

        return {
            "os": f"{platform.system()} {platform.release()}",
            "processor": platform.processor(),
            "cpu_percent": cpu,
            "memory_total_gb": round(mem.total / (1024**3), 1),
            "memory_used_gb": round(mem.used / (1024**3), 1),
            "memory_percent": mem.percent,
            "disk_total_gb": round(disk.total / (1024**3), 1),
            "disk_used_gb": round(disk.used / (1024**3), 1),
            "disk_percent": disk.percent
        }

    def get_running_processes(self) -> List[dict]:
        """Get running processes."""
        import psutil
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                info = proc.info
                processes.append({
                    "pid": info['pid'],
                    "name": info['name'],
                    "cpu": info['cpu_percent'] or 0,
                    "memory_mb": round(info['memory_info'].rss / (1024**2), 1) if info['memory_info'] else 0
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return sorted(processes, key=lambda x: x['memory_mb'], reverse=True)[:30]

    def open_application(self, app_path: str, args: str = "") -> dict:
        """Open a Windows application."""
        cmd = f'start "" "{app_path}" {args}'
        return self.run_command(cmd)

    def type_text(self, text: str, delay: float = 0.05):
        """Type text into focused window."""
        try:
            import pyautogui
            pyautogui.typewrite(text, interval=delay)
        except ImportError:
            pass


async def main():
    """Test browser control."""
    browser = BrowserController(headless=True)
    await browser.start()

    result = await browser.navigate("https://www.google.com")
    print(f"Navigated: {result}")

    results = await browser.search_google("python programming")
    print(f"Found {len(results['results'])} results")
    for r in results['results'][:5]:
        print(f"  - {r['title']}: {r['url'][:60]}")

    path = await browser.screenshot("google_test")
    print(f"Screenshot: {path}")

    await browser.stop()

    # Test desktop control
    desktop = DesktopController()
    info = desktop.get_system_info()
    print(f"\nSystem: {info['os']}, CPU: {info['cpu_percent']}%, RAM: {info['memory_percent']}%")


if __name__ == "__main__":
    asyncio.run(main())
