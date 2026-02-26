# 🎥 Auto Camera Detection Guide

## Overview

Sistem sekarang dapat mendeteksi dan menggunakan kamera external secara otomatis dengan fallback ke built-in camera jika tidak ada external camera.

---

## 📁 File-file Baru

### 1. **camera_detector.py** (Module Utility)

Modul untuk deteksi dan manage kamera devices.

**Class: `CameraDetector`**

- `scan_cameras()` - Scan semua kamera yang tersedia (0-9)
- `prioritize_external_camera()` - Pilih kamera terbaik (prioritas external)
- `list_all_cameras()` - Tampilkan semua kamera
- `get_camera_by_index()` - Get info kamera berdasarkan index

**Function: `open_camera_with_settings()`**

- Open kamera dengan setting optimal (1280x720 @ 30fps)
- Auto-configure buffer dan properties

### 2. **test_camera.py** (Test Script)

Script untuk test camera detection sebelum menjalankan sistem.

---

## 🚀 Cara Penggunaan

### Step 1: Test Camera Detection

Sebelum menjalankan sistem utama, test dulu deteksi kamera:

```bash
python test_camera.py
```

**Output contoh:**

```
============================================================
🎥 CAMERA AUTO-DETECTION TEST
============================================================

🔍 Scanning available cameras...
  ✅ Found: Camera 0 (Index: 0, Res: 1280x720, FPS: 30)
  ✅ Found: Camera 1 (Index: 1, Res: 1920x1080, FPS: 30)

==================================================
📹 Available Cameras:
==================================================
💻 Built-in | Index: 0
   Resolution: 1280x720
   FPS: 30
   Backend: CAP_DSHOW

🔌 External | Index: 1
   Resolution: 1920x1080
   FPS: 30
   Backend: CAP_DSHOW
==================================================

✅ Selected camera: Index 1 (External)
   Resolution: 1920x1080
   Backend: CAP_DSHOW

🔧 Opening camera...
📷 Camera opened successfully
   Requested: 1280x720 @ 30fps
   Actual: 1280x720 @ 30fps

📸 Testing video capture (5 frames)...
   Frame 1: 1280x720 pixels - OK
   Frame 2: 1280x720 pixels - OK
   Frame 3: 1280x720 pixels - OK
   Frame 4: 1280x720 pixels - OK
   Frame 5: 1280x720 pixels - OK

✅ All tests passed!
```

### Step 2: Run Unified Detection (CLI)

```bash
python unified_detection.py
```

Sistem akan otomatis:

1. Deteksi semua kamera yang tersedia
2. Tampilkan list kamera
3. Prioritaskan kamera external
4. Mulai deteksi

**Output:**

```
🔍 Scanning available cameras...
  ✅ Found: Camera 0 (Index: 0, Res: 1280x720, FPS: 30)
  ✅ Found: Camera 1 (Index: 1, Res: 1920x1080, FPS: 30)

✅ Selected camera: Index 1 (External)

==================================================
🎥 UNIFIED FACE & POSE DETECTION SYSTEM
==================================================
Tekan 'Q' untuk keluar
==================================================
```

### Step 3: Run Web System (Web Interface)

```bash
python web_app.py
```

Buka browser: `http://localhost:5000`

Sistem akan otomatis mendeteksi dan menggunakan kamera external saat web app dimulai.

---

## 📊 Camera Priority Logic

### Prioritas Seleksi Kamera:

1. **Kamera dengan index tertinggi** → Biasanya external USB
2. **Fallback ke index terendah** → Built-in camera

**Contoh:**

- Jika ada 2 kamera (Index 0 = Built-in, Index 1 = External)
  → **Pilih Index 1 (External)** ✅

- Jika ada 3 kamera (Index 0 = Built-in, Index 1 = External, Index 2 = External USB)
  → **Pilih Index 2 (USB External)** ✅

- Jika hanya 1 kamera (Index 0 = Built-in)
  → **Pilih Index 0 (Built-in)** ✅

---

## 🔧 Fitur Auto-Camera

### ✅ Apa yang Otomatis Dilakukan:

1. **Auto-Scan**: Scan camera 0-9 saat startup
2. **Smart Selection**: Prioritaskan external, fallback ke built-in
3. **Info Display**: Tampilkan resolution, FPS, backend setiap kamera
4. **Optimal Settings**:
   - Resolution: 1280x720 (bisa adjust)
   - FPS: 30 (optimal untuk detection)
   - Buffer size: 1 (minimize delay)

### 🎯 Keuntungan:

- ✅ Tidak perlu manual select kamera
- ✅ Otomatis prefer external camera
- ✅ Fallback ke built-in jika tidak ada external
- ✅ Consistent resolution & FPS
- ✅ Low latency video stream

---

## 💡 Troubleshooting

### Kamera tidak terdeteksi?

1. **Check sistem:**

   ```bash
   python test_camera.py
   ```

2. **Verify kamera:**
   - Cek Device Manager (Windows)
   - Pastikan kamera tidak sedang digunakan aplikasi lain
   - Try disconnect/reconnect kamera

3. **Update OpenCV jika perlu:**
   ```bash
   pip install --upgrade opencv-python
   ```

### Kamera terdeteksi tapi tidak bisa dibuka?

1. Coba manual specify index:

   ```python
   # Di dalam unified_detection.py atau web_app.py
   cap = open_camera_with_settings(0)  # Force index 0
   ```

2. Check permission:
   - Windows: Run as Administrator
   - Linux: Check user groups
   - macOS: Grant camera permission

### Performa lambat?

1. Kurangi resolution:

   ```python
   open_camera_with_settings(camera_idx, width=640, height=480)
   ```

2. Turunkan FPS:
   ```python
   open_camera_with_settings(camera_idx, fps=15)
   ```

---

## 📝 API Reference

### CameraDetector Class

```python
from camera_detector import CameraDetector

# Inisialisasi
detector = CameraDetector()

# Scan cameras
detector.scan_cameras(max_cameras=10)

# List semua kamera
detector.list_all_cameras()

# Get best camera (external priority)
camera_idx = detector.prioritize_external_camera()

# Get camera info
info = detector.get_camera_by_index(0)
# Output: {
#     'index': 0,
#     'name': 'Camera 0',
#     'resolution': '1280x720',
#     'fps': 30,
#     'backend': 'CAP_DSHOW'
# }
```

### Open Camera Function

```python
from camera_detector import open_camera_with_settings

# Open kamera dengan setting custom
cap = open_camera_with_settings(
    camera_index=1,      # Kamera index
    width=1920,          # Width dalam pixel
    height=1080,         # Height dalam pixel
    fps=30               # Frame per second
)

if cap:
    ret, frame = cap.read()
    cap.release()
```

---

## 🎬 Complete Example

```python
from camera_detector import CameraDetector, open_camera_with_settings

# Step 1: Detect cameras
detector = CameraDetector()
detector.list_all_cameras()

# Step 2: Get best camera
camera_idx = detector.prioritize_external_camera()

# Step 3: Open camera
cap = open_camera_with_settings(camera_idx)

# Step 4: Use camera
if cap:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Process frame
        # ...

        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()

cv2.destroyAllWindows()
```

---

## 📌 Notes

- Sistem ini **compatible dengan Windows 10+**
- Untuk Linux/Mac, gunakan `cv2.CAP_V4L` atau default backend
- External USB camera biasanya mendapat index lebih tinggi
- Built-in camera biasanya selalu di index 0

---

## 🔄 Update Riwayat

- **v1.0** (Jan 29, 2026): Initial auto-detection system
  - Auto-scan cameras 0-9
  - Smart priority selection
  - Cross-platform support (Windows/Linux/Mac)
  - Test script included

---

Selamat menggunakan! 🚀
