"""
Camera Detection Utility Module
Deteksi dan manage camera (built-in, external USB)
"""

import cv2
import subprocess
import platform

class CameraDetector:
    """Deteksi dan manage camera devices"""
    
    def __init__(self):
        self.available_cameras = []
        self.selected_camera = None
        self.camera_info = {}
        self.scan_cameras()
    
    def scan_cameras(self, max_cameras=10):
        """Scan semua camera yang tersedia (0 sampai max_cameras)"""
        print("\n🔍 Scanning available cameras...")
        
        for idx in range(max_cameras):
            backend = cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else 0
            cap = cv2.VideoCapture(idx, backend)
            
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    # Get camera properties
                    width = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
                    height = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    
                    camera_name = f"Camera {idx}"
                    
                    self.available_cameras.append(idx)
                    self.camera_info[idx] = {
                        "index": idx,
                        "name": camera_name,
                        "resolution": f"{int(width)}x{int(height)}",
                        "fps": fps,
                        "backend": "CAP_DSHOW" if backend == cv2.CAP_DSHOW else "Default"
                    }
                    print(f"  ✅ Found: {camera_name} (Index: {idx}, Res: {int(width)}x{int(height)}, FPS: {fps})")
                
                cap.release()
        
        if not self.available_cameras:
            print("  ❌ No cameras found!")
            return False
        
        return True
    
    def get_usb_cameras_windows(self):
        """Deteksi USB cameras khusus Windows"""
        try:
            # Query WMI untuk USB devices
            result = subprocess.run(
                ['wmic', 'logicaldisk', 'get', 'name'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return True
        except Exception as e:
            print(f"⚠️ WMI query failed: {e}")
            return False
    
    def prioritize_external_camera(self):
        """Prioritaskan external camera, fallback ke built-in"""
        if not self.available_cameras:
            print("❌ No cameras available")
            return None
        
        # Prioritas: camera dengan index lebih tinggi (biasanya external)
        # Fallback ke index yang paling rendah
        priority_order = sorted(self.available_cameras, reverse=True)
        
        self.selected_camera = priority_order[0]
        camera_idx = self.selected_camera
        camera_type = "External" if camera_idx > 0 else "Built-in"
        
        print(f"\n✅ Selected camera: Index {camera_idx} ({camera_type})")
        print(f"   Resolution: {self.camera_info[camera_idx]['resolution']}")
        print(f"   Backend: {self.camera_info[camera_idx]['backend']}")
        
        return camera_idx
    
    def get_camera_by_index(self, idx):
        """Get camera info by index"""
        return self.camera_info.get(idx)
    
    def list_all_cameras(self):
        """Print semua camera yang tersedia"""
        if not self.available_cameras:
            print("No cameras found")
            return
        
        print("\n" + "="*50)
        print("📹 Available Cameras:")
        print("="*50)
        for idx in sorted(self.available_cameras):
            info = self.camera_info[idx]
            camera_type = "🔌 External" if idx > 0 else "💻 Built-in"
            print(f"{camera_type} | Index: {idx}")
            print(f"   Resolution: {info['resolution']}")
            print(f"   FPS: {info['fps']}")
            print(f"   Backend: {info['backend']}")
        print("="*50 + "\n")


def open_camera_with_settings(camera_index, width=1280, height=720, fps=30):
    """Open camera dengan setting default"""
    backend = cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else 0
    cap = cv2.VideoCapture(camera_index, backend)
    
    if cap.isOpened():
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_FPS, fps)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize delay
        
        # Verify settings
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = cap.get(cv2.CAP_PROP_FPS)
        
        print(f"📷 Camera opened successfully")
        print(f"   Requested: {width}x{height} @ {fps}fps")
        print(f"   Actual: {actual_width}x{actual_height} @ {actual_fps}fps")
        
        return cap
    else:
        print(f"❌ Failed to open camera at index {camera_index}")
        return None
