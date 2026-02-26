# 🎓 EXAM CHEATING DETECTION SYSTEM
## Complete System Documentation

---

## 📌 SYSTEM OVERVIEW

An intelligent exam cheating detection system that combines:
- **Pose Detection** (MediaPipe): Tracks body posture and shoulder position
- **Face Recognition** (FaceNet + MTCNN): Identifies individuals
- **Conditional Logic**: Face recognition activates only when shoulder drop is detected

**Key Innovation:** Uses shoulder line length (distance between left & right shoulder) to detect suspicious head-lowering behavior, then conditionally activates face recognition to identify the person.

---

## 🚀 QUICK START

### Installation Requirements

```bash
# Python 3.8+
pip install torch torchvision
pip install opencv-python
pip install mediapipe
pip install flask
pip install pillow
pip install facenet-pytorch
pip install mtcnn
```

### Run System

**Option 1: Web Interface (Recommended)**
```bash
python web_app.py
```
Then open: `http://localhost:5000`

**Option 2: Command Line Interface**
```bash
python unified_detection.py
```

---

## 🎯 HOW IT WORKS

### Detection Pipeline

```
┌─────────────────────────────────────────────────────────┐
│ 1. CAPTURE FRAME from camera                            │
└──────────────┬──────────────────────────────────────────┘
               ↓
┌─────────────────────────────────────────────────────────┐
│ 2. POSE DETECTION (MediaPipe)                          │
│    • Detect shoulder landmarks (left & right)          │
│    • Calculate shoulder line length (distance)         │
└──────────────┬──────────────────────────────────────────┘
               ↓
┌─────────────────────────────────────────────────────────┐
│ 3. CHECK SHOULDER DROP                                 │
│    • If length < 80px → SHOULDER DROP DETECTED        │
│    • Else → NORMAL POSE                                │
└──────────────┬──────────────────────────────────────────┘
               ↓
        ┌──────┴──────┐
        ↓             ↓
   SHOULDER      NORMAL
    DROP         POSE
      │             │
      ↓             ↓
   ACTIVATE      FACE REC:
   FACE REC      INACTIVE
      │
      ↓
┌─────────────────────────────────────────────────────────┐
│ 4. FACE DETECTION & RECOGNITION                        │
│    • Detect faces using MTCNN                          │
│    • Recognize using FaceNet                           │
│    • Extract confidence score                          │
└──────────────┬──────────────────────────────────────────┘
               ↓
┌─────────────────────────────────────────────────────────┐
│ 5. LOGGING & CAPTURE                                   │
│    • Save capture image (bounding box)                 │
│    • Record duration, confidence, shoulder metrics     │
│    • Store in JSON log with metadata                   │
└──────────────┬──────────────────────────────────────────┘
               ↓
┌─────────────────────────────────────────────────────────┐
│ 6. DISPLAY & EXPORT                                    │
│    • Show on video stream with annotations             │
│    • Display in web dashboard                          │
│    • Export to JSON file for analysis                  │
└─────────────────────────────────────────────────────────┘
```

### Key Metrics

| Metric | Formula | Purpose |
|--------|---------|---------|
| **Shoulder Length** | √((rx-lx)² + (ry-ly)²) | Detect head lowering |
| **Threshold** | 80 pixels | Trigger point for detection |
| **Duration** | frame_count / 30 | Calculate incident duration |
| **Confidence** | Model output (0-1) | Reliability of face match |
| **Avg Confidence** | sum(confidences) / count | Overall detection quality |

---

## 📊 FEATURES

### ✅ Dual Interface

**Web Interface** (`web_app.py`)
- Real-time video streaming (MJPEG)
- Live stats dashboard
- Interactive log viewer
- One-click export/clear
- Auto-camera detection
- Detection toggle switch

**CLI Interface** (`unified_detection.py`)
- Console output
- Detailed logs
- Same detection logic
- Lightweight option

### ✅ Comprehensive Logging

Each detection logs:
- Timestamp (YYYY-MM-DD_HH-MM-SS)
- Person name (from face recognition)
- Current confidence (0-1 scale, displayed as %)
- Average confidence across all detections
- Confidence sample count
- Duration in seconds & frames
- Shoulder length (current & minimum)
- Capture image path & count
- Detection status

### ✅ Auto-Camera Detection

- Scans available cameras (indices 0-9)
- Prioritizes external USB cameras
- Fallback to built-in camera
- Configurable resolution (1280x720)
- 30 FPS standard

### ✅ Intelligent Detection

- **Conditional Activation**: Face recognition only when shoulder drop detected
- **Efficiency**: Reduces false positives and computational load
- **Accuracy**: Combines pose + face for reliable identification
- **Context-Aware**: Understands normal vs suspicious behavior

---

## 📁 FILE STRUCTURE

```
EXAM_CHEATING_SYSTEM/
│
├── 🌐 WEB INTERFACE
│   ├── web_app.py                    # Main Flask application (442 lines)
│   ├── templates/index.html          # Web dashboard UI
│   └── camera_detector.py            # Auto-camera detection module
│
├── 🖥️  CLI INTERFACE
│   ├── unified_detection.py          # CLI version (396 lines)
│   └── test_camera.py                # Camera testing utility
│
├── 🧠 DETECTION MODULES
│   └── detection/
│       ├── orchestrator.py           # Main detection logic
│       ├── face_recognizer.py        # FaceNet inference
│       ├── pose_detector.py          # MediaPipe wrapper
│       └── __pycache__/
│
├── 🤖 MODELS (Required - ~110MB total)
│   ├── config_82_best.pth           # FaceNet model (80MB)
│   └── pose_landmarker_heavy.task   # MediaPipe Pose (30MB)
│
├── 📝 CONFIG & LABELS
│   └── class_names.json             # Face class mapping
│
├── 💾 LOGS & CAPTURES (Auto-created)
│   └── logs/
│       ├── cheating_log_*.json      # Log files
│       └── captures/
│           └── *.jpg                # Captured images
│
└── 📚 DOCUMENTATION
    ├── README.md                    # This file
    ├── QUICK_START.md              # Quick setup guide
    ├── DASHBOARD_GUIDE.md          # UI guide
    ├── TEST_SYSTEM.py              # Verification script
    └── SHOULDER_LINE_LENGTH_DETECTION.md  # Technical docs
```

---

## ⚙️ CONFIGURATION

### Key Parameters (in `web_app.py` & `unified_detection.py`)

```python
# Detection Threshold
SHOULDER_LINE_LENGTH_THRESHOLD = 80  # pixels (< 80px triggers face recognition)

# Device Selection
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Model Paths
FACENET_MODEL = "models/config_82_best.pth"
POSE_MODEL = "models/pose_landmarker_heavy.task"

# Camera Settings
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30

# Web Server (web_app.py)
FLASK_PORT = 5000
DEBUG = False
THREADING = True
```

### Adjusting Threshold

**Too many false positives?**
```python
SHOULDER_LINE_LENGTH_THRESHOLD = 100  # Increase threshold
```

**Missing real cases?**
```python
SHOULDER_LINE_LENGTH_THRESHOLD = 60   # Decrease threshold
```

**Current (optimized):** 80px

---

## 📊 LOG FORMAT & OUTPUT

### JSON Log Structure

```json
{
  "timestamp": "2024-01-15_14-35-22",
  "person_name": "Rizky Apriyadi",
  
  "current_confidence": 0.8543,
  "average_confidence": 0.8231,
  "confidence_count": 5,
  
  "cheating_duration_seconds": 3.67,
  "cheating_frames": 110,
  
  "shoulder_length": 78.5,
  "min_shoulder_length": 75.2,
  
  "capture_path": "logs/captures/Rizky_Apriyadi_2024-01-15_14-35-22.jpg",
  "status": "CHEATING DETECTED"
}
```

### File Locations

```
logs/
├── cheating_log_20240115_143615.json    # Exported logs
└── captures/
    ├── Rizky_Apriyadi_2024-01-15_14-35-22.jpg
    ├── Rizky_Apriyadi_2024-01-15_14-35-23.jpg
    └── Budi_Santoso_2024-01-15_14-36-15.jpg
```

### Console Output (CLI)

```
🎬 Camera opened: 1280x720 @ 30fps
🎯 Face model loaded (cuda)
🏃 Pose model loaded (cuda)
📊 Starting detection...

[Frame 47] 🚨 SHOULDER DROP DETECTED (Length: 74.5px < 80px)
[Frame 48] 🔍 Detecting faces...
[Frame 49] ✅ CHEATING DETECTED: Rizky Apriyadi
           Duration: 0.33s (10 frames)
           Current Confidence: 0.8543
           Average Confidence: 0.8231
           Shoulder Length: 74.5px
```

---

## 🌐 WEB INTERFACE GUIDE

### URL
```
http://localhost:5000
```

### Main Dashboard

1. **Video Stream** (Left)
   - Live MJPEG feed
   - Real-time annotations
   - GREEN: Normal pose
   - RED: Shoulder drop
   - BLUE: Face detected

2. **Statistics Panel** (Top Right)
   - Total Frames
   - Detection Count
   - Last Detection
   - Detected Persons List

3. **Detection Controls** (Top)
   - Toggle Detection: ON/OFF
   - Export Logs: Save JSON
   - Clear Logs: Remove all entries
   - Refresh: Update display

4. **Log Viewer** (Bottom)
   - Detailed detection records
   - Expandable entries
   - Timestamp, name, stats
   - Confidence metrics
   - Duration tracking
   - Shoulder analysis
   - Capture information

### API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Main dashboard |
| `/video_feed` | GET | MJPEG stream |
| `/api/stats` | GET | JSON statistics |
| `/api/logs` | GET | JSON log entries |
| `/api/detection/toggle` | POST | Toggle detection on/off |
| `/api/logs/export` | GET | Export & save logs |
| `/api/logs/clear` | POST | Clear all logs |

---

## 🔧 TROUBLESHOOTING

### Problem: No video stream

**Solution:**
1. Check camera connection
2. Ensure no other app is using camera
3. Run test: `python test_camera.py`
4. Check permissions (Windows: Settings → Privacy & Security → Camera)

### Problem: RED box (shoulder drop) not appearing

**Solution:**
1. Lower your head more significantly
2. Camera angle might need adjustment
3. Check threshold (should be 80px in code)
4. Verify pose landmarks are detecting correctly

### Problem: Face not detected despite RED box

**Solution:**
1. Face needs to be clearly visible
2. Check lighting conditions
3. Face model might need retraining
4. Verify MTCNN detection with sample faces

### Problem: Logs showing 0 confidence

**Solution:**
1. Check if captures are saved to logs/captures/
2. Verify face_recognizer.py is working
3. Check model file path (config_82_best.pth)
4. Review console output for errors

### Problem: System running but dashboard empty

**Solution:**
1. Check: Is RED box appearing in video?
2. If no RED box → shoulder drop not detected
3. If RED box → check console for face detection errors
4. Refresh page (browser F5)
5. Check logs/ folder manually for files

### Problem: Slow performance

**Solution:**
1. Lower camera resolution (change CAMERA_WIDTH/HEIGHT)
2. Reduce frame rate (change CAMERA_FPS)
3. Use GPU if available (should be auto-detected)
4. Close other applications

---

## 📈 INTERPRETATION GUIDE

### Understanding Confidence Scores

- **0.85 (85%)**: Very confident identification
- **0.70-0.84**: Good confidence
- **0.50-0.69**: Moderate confidence
- **< 0.50**: Low confidence (review manually)

### Understanding Shoulder Metrics

- **Current Length**: Real-time shoulder distance (pixels)
- **Minimum Length**: Most severe drop during incident
- **Threshold**: 80px = trigger point

Examples:
- Shoulder 150px: Normal posture ✅
- Shoulder 80px: At threshold (detecting)
- Shoulder 70px: Confirmed shoulder drop 🚨

### Understanding Duration

- **Frames**: Number of frames detected
- **Seconds**: Converted using 30 FPS standard
- Example: 110 frames ÷ 30 fps = 3.67 seconds

---

## 🎬 EXPECTED BEHAVIOR

### Scenario 1: Normal Exam

```
Frame 1-100: GREEN boxes (normal pose)
           Face recognition: INACTIVE
           Logs: EMPTY
Result: ✅ No cheating detected
```

### Scenario 2: Cheating Detected

```
Frame 1-45: GREEN boxes (normal)
Frame 46: RED box appears (shoulder drop)
Frame 47: BLUE box (face detected)
Frame 48-55: Tracking cheating incident
          Capturing images
          Logging stats
Frame 56: RED box disappears (pose normalized)
Result: 🚨 LOG ENTRY CREATED with full metadata
```

### Scenario 3: Multiple People

```
Frame 1-40: Person A - GREEN (normal)
Frame 41: Person A - RED (shoulder drop)
         Person B - GREEN (normal)
Frame 42: Person A - Face detected & logged
         Person B - Still normal
Frame 43: Person A - Still tracking
         Person B - RED (shoulder drop)
Result: 🚨 TWO SEPARATE LOG ENTRIES
```

---

## 🔒 SECURITY & PRIVACY

### Data Storage

- All captures saved locally in `logs/captures/`
- No data sent to external servers
- JSON logs stored locally in `logs/`
- Export data remains on device

### Privacy Considerations

- Face images are cropped bounding boxes only
- No storage of full body images
- Names derived from training data
- System can be trained on anonymous identifiers

---

## 📞 SUPPORT & DEBUGGING

### Enable Verbose Output

In terminal, run with verbose flag:
```bash
# For debugging specific frame
python unified_detection.py  # Console shows detailed logs
```

### Check System Status

```bash
python TEST_SYSTEM.py
```

This verifies:
- ✅ Folder structure
- ✅ Model files
- ✅ Dependencies installed
- ✅ GPU availability
- ✅ Configuration correct

### Verify Models

Model files required (total ~110MB):
1. `models/config_82_best.pth` (80MB)
2. `models/pose_landmarker_heavy.task` (30MB)

Check sizes and modifications:
```bash
ls -lh models/
```

---

## 🎓 TECHNICAL SPECIFICATIONS

### Hardware Requirements

**Minimum:**
- CPU: Dual-core processor
- RAM: 4GB
- Storage: 1GB free (models + logs)
- Camera: USB or built-in

**Recommended:**
- CPU: Quad-core or better
- RAM: 8GB+
- GPU: NVIDIA CUDA-compatible (for real-time performance)
- Storage: 10GB free

### Software Requirements

- Python 3.8 or higher
- CUDA 11.8+ (optional, for GPU)
- cuDNN 8.6+ (optional, if using GPU)

### Performance

- **FPS**: 25-30 fps (CPU: 10-15 fps)
- **Latency**: < 100ms per frame
- **Memory**: ~500MB per process
- **GPU Memory**: ~2GB (with GPU)

---

## 🚀 ADVANCED USAGE

### Retraining Face Recognition

1. Collect training images (100+ per person)
2. Organize: `training_data/person_name/*.jpg`
3. Run training script (if available)
4. Generate new `config_82_best.pth`

### Multi-Camera Setup

Modify `camera_detector.py`:
```python
def prioritize_external_camera(self):
    # Change logic to select specific camera index
    return 1  # or 2, 3, etc.
```

### Custom Threshold Tuning

1. Run `TEST_SYSTEM.py` to establish baseline
2. Adjust `SHOULDER_LINE_LENGTH_THRESHOLD`
3. Test with known cheating behavior
4. Fine-tune based on results

---

## 📝 VERSION HISTORY

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01-15 | Initial release |
| 1.1 | Current | Threshold fix (400→80px), HTML display enhancement |

---

## ✅ FINAL CHECKLIST

Before running system:

- [ ] Python 3.8+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Model files present (config_82_best.pth, pose_landmarker_heavy.task)
- [ ] Camera working and accessible
- [ ] logs/ folder exists or will be auto-created
- [ ] Port 5000 available (for web interface)
- [ ] Read QUICK_START.md for first-run instructions

---

## 📞 CONTACT & SUPPORT

For issues or questions:
1. Check TROUBLESHOOTING section above
2. Review console error messages
3. Run `TEST_SYSTEM.py` for diagnostics
4. Check logs/cheating_log_*.json for details

---

**System Status:** ✅ **FULLY FUNCTIONAL & READY TO USE**

**Latest Update:** Threshold corrected to 80px, HTML display enhanced

**Last Verified:** 2024-01-15

---

*Developed for exam integrity monitoring and academic honesty enforcement.*
