"""
JARVIS Unified AI System - Executable Build Script
Builds standalone .exe for Windows
"""

import subprocess
import sys
import os
from pathlib import Path

def build_executable():
    """Build JARVIS executable using PyInstaller"""
    
    print("="*60)
    print("JARVIS System - Building Executable")
    print("="*60)
    
    # Check PyInstaller
    try:
        import PyInstaller
        print("[OK] PyInstaller found")
    except ImportError:
        print("[INFO] Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Get paths
    script_dir = Path(__file__).parent
    jarvis_server = script_dir / "jarvis_server.py"
    spec_file = script_dir / "jarvis.spec"
    dist_dir = script_dir / "dist"
    build_dir = script_dir / "build"
    
    if not jarvis_server.exists():
        print(f"[ERROR] jarvis_server.py not found at {jarvis_server}")
        return False
    
    # Clean previous builds
    print("[INFO] Cleaning previous builds...")
    import shutil
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    if build_dir.exists():
        shutil.rmtree(build_dir)
    
    # Build command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--name", "JARVIS_Server",
        "--onedir",  # Use onedir for better performance
        "--windowed",  # No console window
        "--icon", "NONE",  # No icon (can add later)
        "--add-data", "jarvis_dashboard.html;.",
        "--hidden-import", "psutil",
        "--hidden-import", "langchain",
        "--hidden-import", "langchain_openai",
        "--hidden-import", "duckduckgo_search",
        "--hidden-import", "wikipedia",
        "--collect-all", "langchain",
        "--collect-all", "langchain_core",
        "--osx-bundle-identifier", "com.karma.jarvis",
        "--version-file", "version.txt",
        str(jarvis_server)
    ]
    
    print(f"[INFO] Running: {' '.join(cmd)}")
    
    try:
        subprocess.check_call(cmd, cwd=script_dir)
        print("[OK] Build completed successfully!")
        print(f"[INFO] Executable location: {dist_dir / 'JARVIS_Server'}")
        
        # Copy additional files
        print("[INFO] Copying additional files...")
        target_dir = dist_dir / "JARVIS_Server"
        
        # Copy dashboard
        dashboard_src = script_dir / "jarvis_dashboard.html"
        dashboard_dst = target_dir / "jarvis_dashboard.html"
        if dashboard_src.exists():
            shutil.copy2(dashboard_src, dashboard_dst)
            print("[OK] Copied dashboard")
        
        # Copy README
        readme_src = script_dir / "README.md"
        readme_dst = target_dir / "README.md"
        if readme_src.exists():
            shutil.copy2(readme_src, readme_dst)
            print("[OK] Copied README")
        
        # Copy requirements
        req_src = script_dir / "requirements.txt"
        req_dst = target_dir / "requirements.txt"
        if req_src.exists():
            shutil.copy2(req_src, req_dst)
            print("[OK] Copied requirements")
        
        # Create launcher batch file
        launcher = target_dir / "START-JARVIS.bat"
        with open(launcher, 'w') as f:
            f.write("@echo off\n")
            f.write("echo Starting JARVIS Server...\n")
            f.write("start jarvis_dashboard.html\n")
            f.write("JARVIS_Server.exe\n")
            f.write("pause\n")
        print("[OK] Created launcher batch file")
        
        print("\n" + "="*60)
        print("BUILD COMPLETE!")
        print("="*60)
        print(f"\nExecutable: {target_dir / 'JARVIS_Server.exe'}")
        print(f"Launcher: {launcher}")
        print(f"\nTo run JARVIS:")
        print(f"1. Navigate to: {target_dir}")
        print(f"2. Double-click: START-JARVIS.bat")
        print(f"   OR run: JARVIS_Server.exe")
        print(f"3. Open dashboard: jarvis_dashboard.html")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Build failed: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")
        return False

if __name__ == "__main__":
    success = build_executable()
    sys.exit(0 if success else 1)
