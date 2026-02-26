# 🎥 VISUAL WORKFLOW GUIDE

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      EXAM CHEATING DETECTION SYSTEM              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           1. CAPTURE VIDEO FRAME                         ║  │
│  ║  Camera (1280x720 @ 30fps) → Frame Buffer               ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           2. POSE DETECTION (MediaPipe)                 ║  │
│  ║  • Detect 33+ body landmarks                            ║  │
│  ║  • Extract left shoulder (landmark 11)                  ║  │
│  ║  • Extract right shoulder (landmark 12)                 ║  │
│  ║  • Calculate: distance = √((rx-lx)² + (ry-ly)²)        ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │ 3. DECISION: IS SHOULDER_LENGTH < 80px?                   ││
│  ├─────────────────────────────────────────────────────────────┤│
│  │  NO (≥80px)              │              YES (<80px)       ││
│  │  GREEN BOX ✅             │              RED BOX 🚨       ││
│  │  Normal Pose              │              Shoulder Drop    ││
│  │  ↓                        │              ↓                ││
│  │  Skip Face Rec            │              ACTIVATE Face Rec││
│  │  Continue loop            │              ↓               ││
│  │                           │              Continue below  ││
│  └─────────────────────────────────────────────────────────────┘│
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           4. FACE DETECTION (MTCNN)                      ║  │
│  ║  Only runs when shoulder_length < 80px                  ║  │
│  ║  • Detect face regions in frame                         ║  │
│  ║  • Extract bounding boxes                               ║  │
│  ║  • Crop face images                                     ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           5. FACE RECOGNITION (FaceNet)                  ║  │
│  ║  • Pass cropped face to model                           ║  │
│  ║  • Compare to known faces (from model)                  ║  │
│  ║  • Return: (person_name, confidence)                    ║  │
│  ║  Example: ("Rizky Apriyadi", 0.8543)                    ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           6. LOGGING & TRACKING                          ║  │
│  ║  • Record person name                                   ║  │
│  ║  • Track confidence (current & average)                 ║  │
│  ║  • Calculate duration (frames / 30fps)                  ║  │
│  ║  • Save capture image (bounding box crop)               ║  │
│  ║  • Update shoulder metrics (current & min)              ║  │
│  ║  • Create log entry with all metadata                   ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           7. DISPLAY & EXPORT                            ║  │
│  ║  • Draw annotations on video frame                      ║  │
│  ║  • Send to web dashboard (MJPEG)                        ║  │
│  ║  • Update statistics                                    ║  │
│  ║  • Save to JSON (on export)                             ║  │
│  ║  • Export to logs/cheating_log_*.json                   ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                            ↓                                     │
│  ╔═══════════════════════════════════════════════════════════╗  │
│  ║           8. LOOP BACK                                   ║  │
│  ║  Continue to next frame...                              ║  │
│  ║  FPS: 30 (or as fast as possible)                       ║  │
│  ╚═══════════════════════════════════════════════════════════╝  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagram

```
INPUT                    PROCESSING                  OUTPUT
═════════════════════════════════════════════════════════════

Camera Frame
    ↓
    ├─→ MediaPipe
    │   ├─→ Shoulders detected
    │   ├─→ Calculate distance
    │   └─→ Compare to 80px
    │       ├─→ < 80px? YES → Continue ↓
    │       └─→ ≥ 80px? NO  → Skip Face Rec
    │
    ├─→ MTCNN (if shoulder drop)
    │   ├─→ Detect faces
    │   └─→ Extract regions
    │
    ├─→ FaceNet (if shoulder drop)
    │   ├─→ Recognize faces
    │   └─→ Get confidence
    │
    ├─→ Tracker
    │   ├─→ Track per person
    │   ├─→ Accumulate stats
    │   └─→ Calculate metrics
    │
    └─→ Logger
        ├─→ Create JSON entry
        ├─→ Save capture image
        ├─→ Export on demand
        │
        └─→ Web Dashboard
            ├─→ Video Stream
            ├─→ Stats Panel
            ├─→ Log Viewer
            ├─→ Controls
            └─→ API Endpoints
```

---

## Detection States Machine

```
                    START
                      ↓
        ┌─────────────────────────────┐
        │   WAITING FOR SHOULDER DROP │ GREEN BOX
        │  (normal_length ≥ 80px)     │ ───────
        │                             │
        │  • No face rec active       │
        │  • Logs empty               │
        │  • Display "Normal"         │
        └─────────────────────────────┘
                      ↑
                      │ (shoulder normalizes)
                      │
        ┌─────────────┴─────────────┐
        │                           ↓
        │      ┌──────────────────────────────────┐
        │      │ SHOULDER DROP DETECTED           │ RED BOX
        │      │ (shoulder_length < 80px)         │ ───────
        │      │                                  │
        │      │ • Face rec ACTIVE                │
        │      │ • Capture images                 │
        │      │ • Track stats                    │
        │      │ • Update logs                    │
        │      └──────────────────────────────────┘
        │                │
        │                │ (every frame while dropping)
        │                ├─→ Recognize face
        │                ├─→ Update confidence
        │                ├─→ Update duration
        │                └─→ Save capture
        │                │
        │                └─→ While < 80px...
        │
        │      ┌──────────────────────────────────┐
        │      │ CONTINUE TRACKING                │
        │      │ (shoulder_length → increasing)   │
        │      │                                  │
        │      │ • Face rec still active          │
        │      │ • Final stats compiled           │
        │      │ • Log entry complete             │
        │      └──────────────────────────────────┘
        │                │
        └────────────────┘
          (shoulder > 80px)
```

---

## Frame Annotation Legend

```
COLOR  │ MEANING                    │ WHEN SHOWN
───────┼────────────────────────────┼─────────────────────
GREEN  │ Normal Posture ✅          │ shoulder_length ≥ 80px
       │ Face recognition: INACTIVE │
───────┼────────────────────────────┼─────────────────────
RED    │ Shoulder Drop Detected 🚨  │ shoulder_length < 80px
       │ Face recognition: ACTIVE   │
───────┼────────────────────────────┼─────────────────────
BLUE   │ Face Detected & Named      │ When face recognized
       │ "Rizky Apriyadi (0.85)"    │ during shoulder drop
───────┼────────────────────────────┼─────────────────────

ANNOTATIONS ON FRAME:

Normal Pose:
  ┌─────────────────────────────────────┐
  │                                     │
  │     ○ ← Green circles (shoulders)   │
  │    / \                              │
  │   /   \                             │
  │  "Shoulder: 150.3px (NORMAL)"       │
  │  "Face Recognition: INACTIVE"       │
  │                                     │
  └─────────────────────────────────────┘

Shoulder Drop + Face Detected:
  ┌─────────────────────────────────────┐
  │                                     │
  │      ┌──────────┐                   │
  │      │ 👤 Face  │ ← BLUE BOX        │
  │      └──────────┘                   │
  │      / \                            │
  │    ○   ○ ← RED circles              │
  │                                     │
  │  "SHOULDER DROP"                    │
  │  "Length: 74.5px < 80px"            │
  │  "Detected: Rizky Apriyadi"         │
  │  "Confidence: 0.8543"               │
  │                                     │
  └─────────────────────────────────────┘
```

---

## Log Entry Creation Flow

```
DETECTION EVENT
    ↓
    ├─ Get person_name from FaceNet ✓
    ├─ Get confidence score ✓
    ├─ Calculate shoulder_length ✓
    ├─ Get current frame_idx ✓
    │
    ├─→ CREATE TRACKING ENTRY (if first time)
    │   {
    │     'start_frame': frame_idx,
    │     'last_frame': frame_idx,
    │     'confidences': [confidence],
    │     'captures': [path1],
    │     'shoulder_lengths': [shoulder_length]
    │   }
    │
    ├─→ UPDATE TRACKING ENTRY (if continuing)
    │   {
    │     'start_frame': (unchanged),
    │     'last_frame': frame_idx,  ← Updated
    │     'confidences': [..., confidence],  ← Appended
    │     'captures': [..., new_path],  ← Appended
    │     'shoulder_lengths': [..., shoulder_length]  ← Appended
    │   }
    │
    ├─→ CALCULATE STATISTICS
    │   • duration_frames = last_frame - start_frame
    │   • duration_seconds = duration_frames / 30.0
    │   • avg_confidence = sum(confidences) / count
    │   • min_shoulder = min(shoulder_lengths)
    │
    ├─→ CREATE LOG ENTRY JSON
    │   {
    │     "timestamp": "2024-01-15_14-35-22",
    │     "person_name": "Rizky Apriyadi",
    │     "current_confidence": 0.8543,
    │     "average_confidence": 0.8231,
    │     "confidence_count": 5,
    │     "cheating_duration_seconds": 3.67,
    │     "cheating_frames": 110,
    │     "shoulder_length": 78.5,
    │     "min_shoulder_length": 75.2,
    │     "capture_path": "logs/captures/...",
    │     "status": "CHEATING DETECTED"
    │   }
    │
    └─→ STORE LOG ENTRY
        ├─→ Add to in-memory logs[] list
        ├─→ Display on web dashboard
        └─→ Export to JSON (on user request)
```

---

## Confidence Tracking Example

```
SCENARIO: Rizky detected across 5 frames

Frame 1:
  ├─ Confidence: 0.8543
  ├─ Current: [0.8543]
  └─ Average: 0.8543 / 1 = 0.8543 ✓

Frame 2:
  ├─ Confidence: 0.8231
  ├─ Current: [0.8543, 0.8231]
  └─ Average: (0.8543 + 0.8231) / 2 = 0.8387 ✓

Frame 3:
  ├─ Confidence: 0.8456
  ├─ Current: [0.8543, 0.8231, 0.8456]
  └─ Average: (0.8543 + 0.8231 + 0.8456) / 3 = 0.8410 ✓

Frame 4:
  ├─ Confidence: 0.8125
  ├─ Current: [0.8543, 0.8231, 0.8456, 0.8125]
  └─ Average: (sum) / 4 = 0.8339 ✓

Frame 5:
  ├─ Confidence: 0.8178
  ├─ Current: [0.8543, 0.8231, 0.8456, 0.8125, 0.8178]
  └─ Average: (sum) / 5 = 0.8307 ✓

FINAL LOG ENTRY:
  {
    "current_confidence": 0.8178,    ← Last frame
    "average_confidence": 0.8307,    ← Average of all
    "confidence_count": 5,           ← Number of samples
    ...
  }
```

---

## Duration Calculation Example

```
FPS SETTING: 30 fps

DETECTION SPAN: Frame 47 to Frame 157
  ├─ duration_frames = 157 - 47 = 110 frames
  └─ duration_seconds = 110 / 30 = 3.67 seconds

SCENARIO:
  Frame 47:    Shoulder drop detected (RED) 🚨
  Frame 48-156: Continuing detection
  Frame 157:   Last detection before normalization
  
RESULT:
  {
    "cheating_frames": 110,
    "cheating_duration_seconds": 3.67
  }

Note: Actual time depends on FPS:
  • 30fps: 110 frames = 3.67 seconds ✓ (assumed)
  • 20fps: 110 frames = 5.50 seconds
  • 15fps: 110 frames = 7.33 seconds
```

---

## Web Dashboard Screenshot Map

```
┌─────────────────────────────────────────────────────────────┐
│ http://localhost:5000                                       │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ HEADER:                                                     │
│ ╔═══════════════════════════════════════════════════════╗ │
│ ║ 🎓 EXAM CHEATING DETECTION SYSTEM                    ║ │
│ ╚═══════════════════════════════════════════════════════╝ │
│                                                             │
│ MAIN CONTENT:                                              │
│ ┌──────────────────────────┬────────────────────────────┐ │
│ │                          │   STATS:                   │ │
│ │                          │   📊 Total Frames: 2156   │ │
│ │                          │   🎯 Detections: 7        │ │
│ │   VIDEO STREAM           │   🕐 Last Detection:     │ │
│ │   (MJPEG 1280x720)       │       14:35:22           │ │
│ │                          │   👥 Detected Persons:   │ │
│ │   [Live video frame]     │   • Rizky Apriyadi      │ │
│ │   [with annotations]     │   • Budi Santoso        │ │
│ │   [RED/GREEN/BLUE boxes] │                         │ │
│ │                          │                         │ │
│ └──────────────────────────┴────────────────────────────┘ │
│                                                             │
│ CONTROLS:                                                  │
│ [🔲 Detection: ON] [📥 Export] [🗑️ Clear] [🔄 Refresh]    │
│                                                             │
│ LOG VIEWER:                                                │
│ ┌──────────────────────────────────────────────────────┐ │
│ │ Showing 7 detections                                │ │
│ ├──────────────────────────────────────────────────────┤ │
│ │ 📍 2024-01-15 14:35:22 - Rizky Apriyadi             │ │
│ │    ✓ Confidence: 85.43% (avg: 82.31%, 5 samples)    │ │
│ │    ⏱️ Duration: 3.67 sec (110 frames)               │ │
│ │    💪 Shoulder: 78.5px (min: 75.2px)               │ │
│ │    📷 5 captures - Rizky_Apriyadi_2024...jpg       │ │
│ │    ✅ CHEATING DETECTED                            │ │
│ ├──────────────────────────────────────────────────────┤ │
│ │ 📍 2024-01-15 14:36:15 - Budi Santoso              │ │
│ │    ... (similar format)                             │ │
│ └──────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## File System Structure

```
EXAM_CHEATING_SYSTEM/
│
├─ SOURCE CODE
│  ├─ web_app.py .......................... 442 lines
│  ├─ unified_detection.py ............... 396 lines
│  └─ camera_detector.py
│
├─ MODELS (Must exist - ~110MB)
│  ├─ config_82_best.pth ................. 80MB
│  └─ pose_landmarker_heavy.task ......... 30MB
│
├─ CONFIGURATION
│  └─ class_names.json ................... Face labels
│
├─ WEB INTERFACE
│  └─ templates/index.html
│
├─ LOGS (Auto-created)
│  ├─ cheating_log_20240115_143615.json .. Log file
│  └─ captures/
│      ├─ Rizky_Apriyadi_2024-01-15_14-35-22.jpg
│      ├─ Rizky_Apriyadi_2024-01-15_14-35-23.jpg
│      └─ Budi_Santoso_2024-01-15_14-36-15.jpg
│
└─ DOCUMENTATION
   ├─ README.md ........................... Full guide
   ├─ QUICK_START.md ...................... Setup guide
   ├─ DASHBOARD_GUIDE.md .................. UI guide
   ├─ CONFIGURATION.md .................... Settings
   └─ FINAL_SUMMARY.txt ................... Summary
```

---

**Visual documentation complete!** 

All components, flows, and outputs are clearly visualized above.

