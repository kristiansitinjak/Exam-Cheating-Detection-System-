# ✅ PRE-DEPLOYMENT CHECKLIST

## System Readiness Verification

### 🔧 Software Requirements
- [ ] Python 3.8 or higher installed
- [ ] pip package manager working
- [ ] Git (optional, for version control)

### 📦 Python Dependencies
```
Required packages:
- [ ] torch (PyTorch) - pip install torch torchvision
- [ ] opencv-python - pip install opencv-python
- [ ] mediapipe - pip install mediapipe
- [ ] flask - pip install flask
- [ ] pillow - pip install pillow
- [ ] facenet-pytorch - pip install facenet-pytorch
- [ ] mtcnn - pip install mtcnn
```

**Quick Install:**
```bash
pip install torch torchvision opencv-python mediapipe flask pillow facenet-pytorch mtcnn
```

### 🤖 Model Files
- [ ] `models/config_82_best.pth` exists (80MB)
- [ ] `models/pose_landmarker_heavy.task` exists (30MB)
- [ ] Both files are readable
- [ ] Total size ~110MB
- [ ] Location: Relative to script directory

### 📁 Folder Structure
- [ ] `logs/` folder (auto-created if missing)
- [ ] `logs/captures/` subfolder (auto-created if missing)
- [ ] `templates/` folder with `index.html`
- [ ] `detection/` folder (for detection modules)
- [ ] `models/` folder with model files

### 📝 Configuration Files
- [ ] `class_names.json` exists (face class labels)
- [ ] `web_app.py` exists and readable
- [ ] `unified_detection.py` exists and readable
- [ ] `camera_detector.py` exists and readable

### 📊 Code Configuration Verification

**File: web_app.py (Line 35)**
```python
✓ SHOULDER_LINE_LENGTH_THRESHOLD = 80  # MUST be 80, not 400
✓ DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
✓ CAMERA_WIDTH = 1280
✓ CAMERA_HEIGHT = 720
✓ CAMERA_FPS = 30
```

**File: unified_detection.py (Line 26)**
```python
✓ SHOULDER_LINE_LENGTH_THRESHOLD = 80  # MUST be 80, not 400
✓ DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
✓ Camera settings same as above
```

### 🎥 Hardware Requirements

**Minimum:**
- [ ] CPU: Dual-core processor
- [ ] RAM: 4GB free
- [ ] Storage: 1GB free (for models + logs)
- [ ] Camera: Working USB or built-in

**Recommended:**
- [ ] CPU: Quad-core or better
- [ ] RAM: 8GB+
- [ ] GPU: NVIDIA CUDA (for real-time performance)
- [ ] Storage: 10GB free

### 💻 Device Configuration
- [ ] Camera is connected and working
- [ ] Camera has proper permissions (Windows: Settings → Privacy → Camera)
- [ ] No other app is using the camera
- [ ] Port 5000 is available (for web interface)
- [ ] GPU detected (optional but recommended)

### 🧪 Pre-Flight Tests

**Test 1: Python Environment**
```bash
python --version  # Should be 3.8+
✓ Verified: _______
```

**Test 2: PyTorch**
```bash
python -c "import torch; print(torch.__version__); print('CUDA Available:', torch.cuda.is_available())"
✓ Verified: _______
```

**Test 3: OpenCV**
```bash
python -c "import cv2; print(cv2.__version__); cap = cv2.VideoCapture(0); print('Camera:', cap.isOpened()); cap.release()"
✓ Verified: _______
```

**Test 4: All Dependencies**
```bash
python TEST_SYSTEM.py
✓ Verified: _______
```

**Test 5: Model Files**
```bash
python -c "import os; print('FaceNet:', os.path.exists('models/config_82_best.pth')); print('Pose:', os.path.exists('models/pose_landmarker_heavy.task'))"
✓ Verified: _______
```

### 🚀 Deployment Steps

1. **Navigate to project directory**
   ```bash
   cd /path/to/EXAM_CHEATING_SYSTEM
   ✓ Done: _______
   ```

2. **Start web server**
   ```bash
   python web_app.py
   ✓ Done: _______
   ```

3. **Open browser**
   ```
   http://localhost:5000
   ✓ Done: _______
   ```

4. **Test detection**
   - [ ] Video stream visible
   - [ ] GREEN box appears (normal pose)
   - [ ] Lower head to trigger RED box
   - [ ] Face detected (BLUE box)
   - [ ] Check logs in dashboard

### 📋 First Run Checklist

**During First Run:**
- [ ] Console shows "🔧 Using device: cuda" or "cpu"
- [ ] No import errors in terminal
- [ ] Video stream loads in browser
- [ ] Frame counter increments
- [ ] FPS displayed (should be 25-30)
- [ ] "Face Recognition: INACTIVE" shown initially

**During Test Detection:**
- [ ] Pose detection runs (no errors)
- [ ] GREEN box appears for normal pose
- [ ] Shoulder length displayed in console
- [ ] Lower head to trigger RED box
- [ ] Face detection activates
- [ ] Person identified (e.g., "Rizky Apriyadi")
- [ ] Confidence score shown (0-1 scale)
- [ ] Capture image saved to logs/captures/
- [ ] Log entry created (on export)

### 🔍 Verification Outputs

**Expected Console Output:**
```
🔧 Using device: cuda
🎬 Camera opened: 1280x720 @ 30fps
🎯 Face model loaded (cuda)
🏃 Pose model loaded (cuda)
📊 Starting detection...
[Frame 1] Detecting poses...
[Frame 2] Detecting poses...
...
[Frame 47] 🚨 SHOULDER DROP DETECTED
[Frame 48] ✅ CHEATING DETECTED: Rizky Apriyadi
```

**Expected File Creation:**
```
logs/
├── captures/
│   └── Rizky_Apriyadi_2024-01-15_HH-MM-SS.jpg
└── cheating_log_20240115_HHMMSS.json (on export)
```

**Expected Web Dashboard:**
- Real-time video stream
- Stats: Total Frames, Detections, Last Detection
- Detected persons list
- Detection log with details
- Export/Clear buttons

### ⚠️ Common Issues & Solutions

| Issue | Solution | Verified |
|-------|----------|----------|
| No video stream | Check camera connection, run test_camera.py | [ ] |
| RED box not showing | Lower head more, check threshold is 80px | [ ] |
| Logs empty | Check RED box appears, refresh page | [ ] |
| Face not detected | Check lighting, ensure face visible | [ ] |
| Slow performance | Reduce resolution, reduce FPS, close apps | [ ] |
| Port 5000 in use | Change Flask port or free the port | [ ] |
| CUDA not available | System will use CPU (slower but works) | [ ] |
| Model file missing | Download models to models/ folder | [ ] |

### 📊 System Status Indicators

**✅ ALL GREEN (Ready to Deploy):**
- [ ] Python dependencies installed
- [ ] Model files present
- [ ] Threshold = 80px in both files
- [ ] Camera working
- [ ] Port 5000 available
- [ ] All tests pass
- [ ] First run successful

**⚠️ WARNINGS (Address Before Deployment):**
- [ ] Threshold != 80px (must fix)
- [ ] Model files missing (must download)
- [ ] Dependencies missing (must install)
- [ ] Camera not working (must troubleshoot)
- [ ] Port 5000 in use (must free or change)

**❌ ERRORS (Cannot Deploy):**
- [ ] Python < 3.8 installed
- [ ] No camera available
- [ ] Critical dependency not installing
- [ ] Model files cannot download
- [ ] Disk space < 1GB

### 📈 Performance Baseline

**Expected Performance (First Run):**
- Video latency: < 500ms
- Face detection: 1-5fps (with detection active)
- Logging: Instant (< 100ms)
- Export: < 1s for 100 logs
- Memory: 500MB-2GB
- CPU: 20-40% (without GPU)
- GPU: 50-80% (with CUDA)

### 🎓 Final Sign-Off

**Project Manager:**
- Name: ________________
- Date: ________________
- Sign: ________________
- Status: ✅ READY FOR DEPLOYMENT

**Technical Lead:**
- Name: ________________
- Date: ________________
- Sign: ________________
- Notes: _______________

**Quality Assurance:**
- Name: ________________
- Date: ________________
- Sign: ________________
- Issues Found: ________

---

## 📞 Support Contacts

**For Technical Issues:**
1. Check TROUBLESHOOTING section in README.md
2. Run TEST_SYSTEM.py for diagnostics
3. Review console output for error messages
4. Check documentation (QUICK_START.md, DASHBOARD_GUIDE.md)

**Common Contact Points:**
- Python Issues: https://www.python.org/
- PyTorch: https://pytorch.org/
- MediaPipe: https://mediapipe.dev/
- OpenCV: https://opencv.org/
- Flask: https://flask.palletsprojects.com/

---

**Deployment Ready:** ✅ **YES** (once all checkboxes completed)

**Last Updated:** 2024-01-15

**System Version:** 1.1 (Threshold optimized to 80px)

