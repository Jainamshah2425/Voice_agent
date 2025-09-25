#!/usr/bin/env python3
"""
Setup script for the Voice-Enabled AI Assistant

This script helps set up the development environment and dependencies.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    print(f"✓ Python {sys.version.split()[0]} detected")

def install_requirements():
    """Install Python requirements"""
    print("Installing Python dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        sys.exit(1)

def check_ffmpeg():
    """Check if FFmpeg is available for audio processing"""
    if shutil.which("ffmpeg"):
        print("✓ FFmpeg detected")
    else:
        print("⚠️  FFmpeg not found. Some audio formats may not work properly.")
        print("   Install FFmpeg from: https://ffmpeg.org/download.html")

def setup_environment_file():
    """Set up environment file from example"""
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if not env_file.exists() and env_example.exists():
        shutil.copy(env_example, env_file)
        print("✓ Created .env file from example")
        print("⚠️  Please edit .env file with your actual API keys")
    elif env_file.exists():
        print("✓ .env file already exists")
    else:
        print("⚠️  No .env.example file found")

def setup_credentials_file():
    """Set up credentials file from example"""
    cred_file = Path("credentials.json")
    cred_example = Path("credentials.json.example")
    
    if not cred_file.exists() and cred_example.exists():
        shutil.copy(cred_example, cred_file)
        print("✓ Created credentials.json file from example")
        print("⚠️  Please edit credentials.json with your actual Google API credentials")
    elif cred_file.exists():
        print("✓ credentials.json file already exists")
    else:
        print("⚠️  No credentials.json.example file found")

def create_temp_directory():
    """Create temporary directory for audio files"""
    temp_dir = Path("temp_audio")
    temp_dir.mkdir(exist_ok=True)
    print("✓ Created temporary audio directory")

def run_setup():
    """Run the complete setup process"""
    print("🎤 Voice-Enabled AI Assistant Setup")
    print("=" * 40)
    
    # Check Python version
    check_python_version()
    
    # Install requirements
    install_requirements()
    
    # Check for FFmpeg
    check_ffmpeg()
    
    # Setup configuration files
    setup_environment_file()
    setup_credentials_file()
    
    # Create directories
    create_temp_directory()
    
    print("\n" + "=" * 40)
    print("🎉 Setup completed!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Edit credentials.json with your Google API credentials")
    print("3. Run: streamlit run app.py")
    print("\nFor API key setup instructions, see README.md")

if __name__ == "__main__":
    run_setup()