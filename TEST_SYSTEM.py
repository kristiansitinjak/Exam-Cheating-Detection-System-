#!/usr/bin/env python3
"""
TEST SCRIPT - Verifikasi semua komponen sistem
"""

import os
import json
import torch
import cv2
from pathlib import Path

def check_structure():
    """Check folder structure"""
    print("=" * 60)
    print("1️⃣ CHECKING FOLDER STRUCTURE")
    print("=" * 60)
    
    required_dirs = [
        "logs",
        "logs/captures",
        "models",
        "detection",
        "templates",
        "web"
    ]
    
    for dir_path in required_dirs:
        exists = os.path.isdir(dir_path)
        status = "✅" if exists else "❌"
        print(f"{status} {dir_path}")
    
    print()

def check_models():
    """Check if models exist"""
    print("=" * 60)
    print("2️⃣ CHECKING MODELS")
    print("=" * 60)
    
    models = {
        "models/config_82_best.pth": "FaceNet Model",
        "models/pose_landmarker_heavy.task": "Pose Model"
    }
    
    for model_path, name in models.items():
        exists = os.path.isfile(model_path)
        size = os.path.getsize(model_path) / (1024*1024) if exists else 0
        status = "✅" if exists else "❌"
        print(f"{status} {name}: {model_path} ({size:.1f}MB)")
    
    print()

def check_dependencies():
    """Check if dependencies are installed"""
    print("=" * 60)
    print("3️⃣ CHECKING DEPENDENCIES")
    print("=" * 60)
    
    dependencies = {
        "cv2": "OpenCV",
        "torch": "PyTorch",
        "mediapipe": "MediaPipe",
        "flask": "Flask",
        "PIL": "Pillow",
        "facenet_pytorch": "FaceNet-PyTorch",
        "mtcnn": "MTCNN"
    }
    
    for module_name, display_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"✅ {display_name}")
        except ImportError:
            print(f"❌ {display_name} - MISSING!")
    
    print()

def check_gpu():
    """Check GPU availability"""
    print("=" * 60)
    print("4️⃣ CHECKING GPU/DEVICE")
    print("=" * 60)
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Device: {device.upper()}")
    if device == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"CUDA Version: {torch.version.cuda}")
    print()

def check_python_files():
    """Check main Python files"""
    print("=" * 60)
    print("5️⃣ CHECKING PYTHON FILES")
    print("=" * 60)
    
    files = {
        "web_app.py": "Web Application",
        "unified_detection.py": "CLI Detection",
        "camera_detector.py": "Camera Detector",
        "detection/orchestrator.py": "Detection Orchestrator",
        "detection/face_recognizer.py": "Face Recognizer",
        "detection/pose_detector.py": "Pose Detector"
    }
    
    for file_path, name in files.items():
        exists = os.path.isfile(file_path)
        size = os.path.getsize(file_path) if exists else 0
        status = "✅" if exists else "❌"
        print(f"{status} {name}: {file_path} ({size} bytes)")
    
    print()

def check_config():
    """Check configuration"""
    print("=" * 60)
    print("6️⃣ CHECKING CONFIGURATION")
    print("=" * 60)
    
    try:
        with open("web_app.py", "r") as f:
            content = f.read()
            
        # Check threshold
        if "SHOULDER_LINE_LENGTH_THRESHOLD = 80" in content:
            print("✅ Shoulder threshold: 80px (CORRECT)")
        elif "SHOULDER_LINE_LENGTH_THRESHOLD = 400" in content:
            print("❌ Shoulder threshold: 400px (WRONG - should be 80)")
        else:
            print("⚠️ Shoulder threshold: Not found")
        
        # Check logging setup
        if "logs/captures" in content:
            print("✅ Capture directory setup: logs/captures")
        else:
            print("❌ Capture directory setup: Missing")
            
    except Exception as e:
        print(f"❌ Error checking config: {e}")
    
    print()

def check_json_logs():
    """Check existing logs"""
    print("=" * 60)
    print("7️⃣ CHECKING EXISTING LOGS")
    print("=" * 60)
    
    log_dir = "logs/cheating_log*.json"
    json_files = list(Path("logs").glob("cheating_log*.json"))
    
    if json_files:
        print(f"Found {len(json_files)} log file(s):")
        for log_file in sorted(json_files):
            try:
                with open(log_file, "r") as f:
                    data = json.load(f)
                    print(f"  📄 {log_file.name}: {len(data)} entries")
            except:
                print(f"  ❌ {log_file.name}: Error reading")
    else:
        print("📭 No log files yet (system not run yet)")
    
    # Check captures
    capture_files = list(Path("logs/captures").glob("*.jpg"))
    if capture_files:
        print(f"\nFound {len(capture_files)} capture image(s):")
        for img_file in sorted(capture_files)[:5]:  # Show first 5
            print(f"  🖼️  {img_file.name}")
        if len(capture_files) > 5:
            print(f"  ... and {len(capture_files) - 5} more")
    else:
        print("\n📭 No captures yet (system not run yet)")
    
    print()

def main():
    """Run all checks"""
    print("\n")
    print("🔍 EXAM CHEATING DETECTION SYSTEM - VERIFICATION TEST")
    print("=" * 60)
    print()
    
    check_structure()
    check_models()
    check_dependencies()
    check_gpu()
    check_python_files()
    check_config()
    check_json_logs()
    
    print("=" * 60)
    print("✅ VERIFICATION COMPLETE")
    print("=" * 60)
    print("\nTo start the system:")
    print("  1. Web Interface: python web_app.py")
    print("     → Then open: http://localhost:5000")
    print()
    print("  2. CLI Interface: python unified_detection.py")
    print()

if __name__ == "__main__":
    main()
