"""
Specialized AI Agents for JARVIS System
========================================
Coding Agent, Research Agent, Trading Agent
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass

# Add parent to path
sys.path.insert(0, str(Path.home()))

# Try to import LangChain
try:
    from langchain_core.tools import Tool
    from langchain_openai import ChatOpenAI
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("[WARN] LangChain not available - agents will use basic mode")


# ═══════════════════════════════════════════════
# CODING AGENT
# ═══════════════════════════════════════════════

class CodingAgent:
    """
    AI agent specialized in coding tasks:
    - Code generation
    - Code review
    - Bug fixing
    - Test generation
    - Refactoring
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY') or os.environ.get('OPENROUTER_API_KEY')
        self.llm = None
        self.available = False
        
        if self.api_key and LANGCHAIN_AVAILABLE:
            self.llm = ChatOpenAI(
                model="claude-sonnet-4-5-20250929",
                temperature=0.3,
                api_key=self.api_key,
                base_url="https://openrouter.ai/api/v1" if 'openrouter' in os.environ.get('OPENROUTER_API_KEY', '') else None
            )
            self.available = True
        
        self.tools = self._create_tools()
    
    def _create_tools(self) -> List[Tool]:
        """Create coding tools"""
        tools = []
        
        # Tool 1: File Reader
        def read_file_func(path: str) -> str:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
            except Exception as e:
                return f"Error reading file: {e}"
        
        tools.append(Tool(
            name="Read File",
            func=read_file_func,
            description="Read contents of a file. Input: file path. Returns: file contents."
        ))
        
        # Tool 2: File Writer
        def write_file_func(args: str) -> str:
            try:
                path, content = args.split('\n', 1)
                Path(path).parent.mkdir(parents=True, exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return f"Successfully wrote to {path}"
            except Exception as e:
                return f"Error writing file: {e}"
        
        tools.append(Tool(
            name="Write File",
            func=write_file_func,
            description="Write content to a file. Input: path\\ncontent. Returns: success/error message."
        ))
        
        # Tool 3: Run Command
        def run_command_func(cmd: str) -> str:
            try:
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
                return f"stdout: {result.stdout}\nstderr: {result.stderr}\nreturncode: {result.returncode}"
            except Exception as e:
                return f"Command error: {e}"
        
        tools.append(Tool(
            name="Run Command",
            func=run_command_func,
            description="Execute a shell command. Input: command. Returns: stdout, stderr, return code."
        ))
        
        # Tool 4: List Directory
        def list_dir_func(path: str) -> str:
            try:
                items = list(Path(path).iterdir())
                return '\n'.join([f"{'[DIR]' if i.is_dir() else '[FILE]'} {i.name}") for i in items])
            except Exception as e:
                return f"Error listing directory: {e}"
        
        tools.append(Tool(
            name="List Directory",
            func=list_dir_func,
            description="List directory contents. Input: directory path. Returns: list of files and directories."
        ))
        
        return tools
    
    def generate_code(self, prompt: str, language: str = "python") -> dict:
        """Generate code from a prompt"""
        if not self.available:
            return self._fallback_generate(prompt, language)
        
        system_prompt = f"""You are an expert {language} developer. Generate clean, production-ready code.
Include:
- Clear function/class names
- Type hints
- Docstrings
- Error handling
- Comments for complex logic

Return ONLY the code, no explanations."""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "{input}")
            ]) | self.llm | StrOutputParser()
            
            code = chain.invoke({"input": prompt})
            
            return {
                "success": True,
                "code": code,
                "language": language,
                "agent": "coding_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def review_code(self, code: str) -> dict:
        """Review code for issues and improvements"""
        if not self.available:
            return {"error": "LLM not available"}
        
        system_prompt = """You are a senior code reviewer. Analyze the code for:
1. Bugs and potential issues
2. Security vulnerabilities
3. Performance problems
4. Code style and best practices
5. Missing error handling
6. Opportunities for refactoring

Provide specific, actionable feedback in markdown format."""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Review this code:\n\n```{code}```")
            ]) | self.llm | StrOutputParser()
            
            review = chain.invoke({"code": code})
            
            return {
                "success": True,
                "review": review,
                "agent": "coding_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def fix_bug(self, code: str, error_message: str, description: str) -> dict:
        """Fix a bug in code"""
        if not self.available:
            return {"error": "LLM not available"}
        
        system_prompt = """You are an expert debugger. Fix the bug in the code.
Provide:
1. Explanation of what caused the bug
2. The fixed code
3. How to prevent similar bugs in the future"""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Code:\n```{code}```\n\nError: {error}\n\nDescription: {desc}")
            ]) | self.llm | StrOutputParser()
            
            result = chain.invoke({"code": code, "error": error_message, "desc": description})
            
            return {
                "success": True,
                "fix": result,
                "agent": "coding_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def generate_tests(self, code: str, framework: str = "pytest") -> dict:
        """Generate tests for code"""
        if not self.available:
            return {"error": "LLM not available"}
        
        system_prompt = f"""You are a testing expert. Generate comprehensive {framework} tests.
Include:
- Unit tests for all functions
- Edge cases
- Error cases
- Mock external dependencies
- Clear test names following convention"""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Generate tests for this code:\n```{code}```")
            ]) | self.llm | StrOutputParser()
            
            tests = chain.invoke({"code": code})
            
            return {
                "success": True,
                "tests": tests,
                "framework": framework,
                "agent": "coding_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _fallback_generate(self, prompt: str, language: str) -> dict:
        """Fallback without LLM"""
        return {
            "success": False,
            "error": "LLM not available. Please configure OPENAI_API_KEY or OPENROUTER_API_KEY"
        }


# ═══════════════════════════════════════════════
# RESEARCH AGENT
# ═══════════════════════════════════════════════

class ResearchAgent:
    """
    AI agent specialized in research tasks:
    - Web search
    - Information synthesis
    - Summarization
    - Competitive analysis
    - Literature review
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY') or os.environ.get('OPENROUTER_API_KEY')
        self.llm = None
        self.available = False
        
        if self.api_key and LANGCHAIN_AVAILABLE:
            self.llm = ChatOpenAI(
                model="claude-sonnet-4-5-20250929",
                temperature=0.5,
                api_key=self.api_key,
                base_url="https://openrouter.ai/api/v1" if 'openrouter' in os.environ.get('OPENROUTER_API_KEY', '') else None
            )
            self.available = True
        
        self.tools = self._create_tools()
    
    def _create_tools(self) -> List[Tool]:
        """Create research tools"""
        tools = []
        
        # Tool 1: DuckDuckGo Search
        try:
            from duckduckgo_search import DDGS
            
            def web_search_func(query: str) -> str:
                try:
                    results = DDGS().text(query, max_results=10)
                    return json.dumps(results)
                except Exception as e:
                    return f"Search error: {e}"
            
            tools.append(Tool(
                name="Web Search",
                func=web_search_func,
                description="Search the web. Input: search query. Returns: JSON with results."
            ))
        except ImportError:
            print("[WARN] duckduckgo_search not installed")
        
        # Tool 2: Wikipedia
        try:
            import wikipedia
            
            def wikipedia_func(query: str) -> str:
                try:
                    return wikipedia.summary(query, sentences=10)
                except Exception as e:
                    return f"Wikipedia error: {e}"
            
            tools.append(Tool(
                name="Wikipedia",
                func=wikipedia_func,
                description="Search Wikipedia. Input: topic. Returns: summary."
            ))
        except ImportError:
            print("[WARN] wikipedia not installed")
        
        return tools
    
    def research_topic(self, topic: str, depth: str = "comprehensive") -> dict:
        """Research a topic comprehensively"""
        if not self.available:
            return self._fallback_research(topic)
        
        system_prompt = """You are an expert researcher. Create a comprehensive research report.
Structure:
1. Executive Summary (2-3 sentences)
2. Key Concepts & Definitions
3. Current State & Recent Developments
4. Major Players/Organizations
5. Technologies & Methodologies
6. Pros/Cons or Benefits/Challenges
7. Future Outlook
8. Sources & References

Use markdown formatting. Be factual and cite sources."""

        try:
            # If tools available, gather data first
            context = ""
            for tool in self.tools:
                try:
                    result = tool.func(f"{topic} 2025 2026")
                    context += f"\n{tool.name}: {result[:1000]}"
                except:
                    pass
            
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Research topic: {topic}\n\nContext: {context}")
            ]) | self.llm | StrOutputParser()
            
            report = chain.invoke({"topic": topic, "context": context[:3000]})
            
            return {
                "success": True,
                "topic": topic,
                "report": report,
                "depth": depth,
                "agent": "research_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def summarize_text(self, text: str, length: str = "medium") -> dict:
        """Summarize a long text"""
        if not self.available:
            return {"error": "LLM not available"}
        
        length_map = {
            "short": "1-2 paragraphs",
            "medium": "3-5 paragraphs",
            "long": "1 page"
        }
        
        system_prompt = f"""Summarize this text in {length_map.get(length, 'medium')}.
Extract key points, main arguments, and important conclusions.
Use bullet points for clarity."""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Summarize:\n\n{text}")
            ]) | self.llm | StrOutputParser()
            
            summary = chain.invoke({"text": text[:10000]})  # Limit input
            
            return {
                "success": True,
                "summary": summary,
                "original_length": len(text),
                "agent": "research_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def compare_items(self, items: List[str], criteria: List[str] = None) -> dict:
        """Compare multiple items"""
        if not self.available:
            return {"error": "LLM not available"}
        
        if criteria is None:
            criteria = ["features", "pros", "cons", "use cases", "pricing"]
        
        system_prompt = f"""Compare these items across these criteria: {', '.join(criteria)}.
Create a detailed comparison with:
1. Overview table
2. Detailed analysis for each criterion
3. Recommendation based on different use cases

Use markdown tables where appropriate."""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Compare: {items}")
            ]) | self.llm | StrOutputParser()
            
            comparison = chain.invoke({"items": ', '.join(items)})
            
            return {
                "success": True,
                "items": items,
                "comparison": comparison,
                "agent": "research_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _fallback_research(self, topic: str) -> dict:
        """Fallback without LLM"""
        return {
            "success": False,
            "error": "LLM not available. Please configure API key."
        }


# ═══════════════════════════════════════════════
# TRADING AGENT
# ═══════════════════════════════════════════════

class TradingAgent:
    """
    AI agent specialized in trading analysis:
    - Crypto price monitoring
    - Technical analysis
    - Market sentiment
    - Alert generation
    - Portfolio tracking
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY') or os.environ.get('OPENROUTER_API_KEY')
        self.llm = None
        self.available = False
        
        if self.api_key and LANGCHAIN_AVAILABLE:
            self.llm = ChatOpenAI(
                model="claude-sonnet-4-5-20250929",
                temperature=0.3,
                api_key=self.api_key,
                base_url="https://openrouter.ai/api/v1" if 'openrouter' in os.environ.get('OPENROUTER_API_KEY', '') else None
            )
            self.available = True
        
        self.price_cache = {}
        self.alerts = []
    
    def get_crypto_prices(self, symbols: List[str] = None) -> dict:
        """Get current crypto prices from CoinGecko"""
        if symbols is None:
            symbols = ['bitcoin', 'ethereum', 'solana', 'cardano', 'polkadot']
        
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={','.join(symbols)}&vs_currencies=usd&include_24hr_change=true"
            import urllib.request
            with urllib.request.urlopen(url, timeout=10) as resp:
                data = json.loads(resp.read().decode())
            
            self.price_cache = {**self.price_cache, **data}
            
            formatted = {}
            for symbol, info in data.items():
                formatted[symbol] = {
                    'price': info.get('usd', 0),
                    'change_24h': info.get('usd_24h_change', 0)
                }
            
            return {
                "success": True,
                "prices": formatted,
                "timestamp": __import__('time').time(),
                "agent": "trading_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def analyze_price(self, symbol: str, data: dict = None) -> dict:
        """Analyze price data"""
        if not self.available:
            return self._fallback_analysis(symbol)
        
        if data is None:
            price_data = self.get_crypto_prices([symbol])
            if not price_data.get('success'):
                return price_data
            data = price_data['prices'].get(symbol, {})
        
        system_prompt = """You are a crypto trading analyst. Provide technical analysis.
Include:
1. Current price and 24h change
2. Support/resistance levels (estimate)
3. Trend analysis
4. Trading recommendation (bullish/bearish/neutral)
5. Risk assessment

Be concise and actionable."""

        try:
            chain = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", "Analyze {symbol}: Price ${price}, 24h change {change}%")
            ]) | self.llm | StrOutputParser()
            
            analysis = chain.invoke({
                "symbol": symbol,
                "price": data.get('price', 0),
                "change": data.get('change_24h', 0)
            })
            
            return {
                "success": True,
                "symbol": symbol,
                "analysis": analysis,
                "data": data,
                "agent": "trading_agent"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def set_alert(self, symbol: str, condition: str, target_price: float) -> dict:
        """Set a price alert"""
        alert = {
            "id": len(self.alerts) + 1,
            "symbol": symbol,
            "condition": condition,  # "above" or "below"
            "target_price": target_price,
            "active": True,
            "created": __import__('time').time()
        }
        self.alerts.append(alert)
        
        return {
            "success": True,
            "alert": alert,
            "message": f"Alert set: Notify when {symbol} goes {condition} ${target_price}",
            "agent": "trading_agent"
        }
    
    def check_alerts(self, current_prices: dict = None) -> List[dict]:
        """Check if any alerts are triggered"""
        if current_prices is None:
            price_data = self.get_crypto_prices()
            if not price_data.get('success'):
                return []
            current_prices = price_data['prices']
        
        triggered = []
        for alert in self.alerts:
            if not alert['active']:
                continue
            
            symbol = alert['symbol']
            if symbol not in current_prices:
                continue
            
            current_price = current_prices[symbol]['price']
            
            if alert['condition'] == 'above' and current_price >= alert['target_price']:
                alert['active'] = False
                triggered.append({
                    **alert,
                    "current_price": current_price,
                    "message": f"🚀 {symbol.upper()} is ABOVE ${alert['target_price']}! Now: ${current_price}"
                })
            elif alert['condition'] == 'below' and current_price <= alert['target_price']:
                alert['active'] = False
                triggered.append({
                    **alert,
                    "current_price": current_price,
                    "message": f"📉 {symbol.upper()} is BELOW ${alert['target_price']}! Now: ${current_price}"
                })
        
        return triggered
    
    def portfolio_summary(self, holdings: Dict[str, float]) -> dict:
        """Calculate portfolio value"""
        price_data = self.get_crypto_prices(list(holdings.keys()))
        if not price_data.get('success'):
            return price_data
        
        prices = price_data['prices']
        total_value = 0
        breakdown = []
        
        for symbol, amount in holdings.items():
            if symbol not in prices:
                continue
            value = amount * prices[symbol]['price']
            total_value += value
            breakdown.append({
                "symbol": symbol,
                "amount": amount,
                "price": prices[symbol]['price'],
                "value": value,
                "change_24h": prices[symbol]['change_24h']
            })
        
        return {
            "success": True,
            "total_value_usd": total_value,
            "holdings": breakdown,
            "agent": "trading_agent"
        }
    
    def _fallback_analysis(self, symbol: str) -> dict:
        """Fallback without LLM"""
        return {
            "success": False,
            "error": "LLM not available"
        }


# ═══════════════════════════════════════════════
# FACTORY FUNCTIONS
# ═══════════════════════════════════════════════

def get_coding_agent(api_key: str = None) -> CodingAgent:
    """Get Coding Agent instance"""
    return CodingAgent(api_key)

def get_research_agent(api_key: str = None) -> ResearchAgent:
    """Get Research Agent instance"""
    return ResearchAgent(api_key)

def get_trading_agent(api_key: str = None) -> TradingAgent:
    """Get Trading Agent instance"""
    return TradingAgent(api_key)


# ═══════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════

if __name__ == '__main__':
    print("="*60)
    print("Specialized AI Agents Test")
    print("="*60)
    
    # Test Coding Agent
    print("\n=== Coding Agent ===")
    coding = get_coding_agent()
    if coding.available:
        result = coding.generate_code("Create a function that calculates fibonacci sequence")
        print(f"Code generation: {'✅' if result.get('success') else '❌'}")
    else:
        print("Coding agent not available (missing API key)")
    
    # Test Research Agent
    print("\n=== Research Agent ===")
    research = get_research_agent()
    if research.available:
        result = research.research_topic("Quantum computing")
        print(f"Research: {'✅' if result.get('success') else '❌'}")
    else:
        print("Research agent not available")
    
    # Test Trading Agent
    print("\n=== Trading Agent ===")
    trading = get_trading_agent()
    result = trading.get_crypto_prices()
    print(f"Prices: {'✅' if result.get('success') else '❌'}")
    if result.get('prices'):
        for symbol, data in result['prices'].items():
            print(f"  {symbol}: ${data['price']:,.2f} ({data['change_24h']:+.2f}%)")
    
    print("\n[OK] Test complete!")
