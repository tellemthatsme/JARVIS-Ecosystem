"""
JARVIS API Key Test Script
Tests your OpenRouter and OpenAI API keys
"""

import os
import sys
import json
import urllib.request
from pathlib import Path

def load_env():
    """Load .env file"""
    env_path = Path.home() / ".env"
    if env_path.exists():
        print(f"[INFO] Loading .env from {env_path}")
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

def test_openrouter():
    """Test OpenRouter API key"""
    api_key = os.environ.get('OPENROUTER_API_KEY')
    
    if not api_key:
        print("[SKIP] OPENROUTER_API_KEY not set")
        return False
    
    print(f"[TEST] OpenRouter API Key: {api_key[:15]}...")
    
    # Test 1: Key validation endpoint
    try:
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/auth/key",
            headers={"Authorization": f"Bearer {api_key}"},
            method="GET"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode())
            print(f"[OK] OpenRouter key is valid!")
            print(f"     Label: {result.get('label', 'Unknown')}")
            print(f"     Usage: ${result.get('usage', 0):.4f}")
            return True
    except Exception as e:
        print(f"[WARN] OpenRouter key validation failed: {e}")
    
    # Test 2: Try a simple completion
    print("[TEST] Trying completion request...")
    try:
        payload = {
            "model": "meta-llama/llama-3.1-8b-instruct:free",
            "messages": [{"role": "user", "content": "Say 'Hello' in one word"}],
            "max_tokens": 10
        }
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "https://openrouter.ai/api/v1/chat/completions",
            data=req_data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "HTTP-Referer": "http://localhost:9000",
                "X-Title": "JARVIS Test"
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode())
            response = result.get("choices", [{}])[0].get("message", {}).get("content", "No response")
            print(f"[OK] OpenRouter completion successful!")
            print(f"     Model: {result.get('model', 'unknown')}")
            print(f"     Response: {response.strip()}")
            return True
    except Exception as e:
        print(f"[FAIL] OpenRouter test failed: {e}")
        return False

def test_openai():
    """Test OpenAI API key"""
    api_key = os.environ.get('OPENAI_API_KEY')
    
    if not api_key:
        print("[SKIP] OPENAI_API_KEY not set")
        return False
    
    print(f"[TEST] OpenAI API Key: {api_key[:15]}...")
    
    try:
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": "Say 'Hello' in one word"}],
            "max_tokens": 10
        }
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=req_data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode())
            response = result.get("choices", [{}])[0].get("message", {}).get("content", "No response")
            print(f"[OK] OpenAI completion successful!")
            print(f"     Model: {result.get('model', 'unknown')}")
            print(f"     Response: {response.strip()}")
            return True
    except Exception as e:
        print(f"[FAIL] OpenAI test failed: {e}")
        return False

def main():
    print("="*60)
    print("JARVIS API Key Test")
    print("="*60)
    print()
    
    # Load environment
    load_env()
    print()
    
    # Test OpenRouter
    print("-"*60)
    print("Testing OpenRouter...")
    print("-"*60)
    openrouter_ok = test_openrouter()
    print()
    
    # Test OpenAI
    print("-"*60)
    print("Testing OpenAI...")
    print("-"*60)
    openai_ok = test_openai()
    print()
    
    # Summary
    print("="*60)
    print("SUMMARY")
    print("="*60)
    print(f"OpenRouter: {'✅ WORKING' if openrouter_ok else '❌ FAILED'}")
    print(f"OpenAI:     {'✅ WORKING' if openai_ok else '❌ FAILED'}")
    print()
    
    if openrouter_ok or openai_ok:
        print("🎉 At least one API key is working! JARVIS is ready.")
        print()
        print("Next steps:")
        print("1. Run: python jarvis_server.py")
        print("2. Open: jarvis_dashboard.html")
        print("3. Test voice commands!")
    else:
        print("⚠️  No API keys working. Check your .env file.")
        print()
        print("Troubleshooting:")
        print("1. Verify keys are correct (no extra spaces)")
        print("2. Check if keys have expired")
        print("3. Ensure .env file is at: C:\\Users\\karma\\.env")
    
    print()

if __name__ == '__main__':
    main()
