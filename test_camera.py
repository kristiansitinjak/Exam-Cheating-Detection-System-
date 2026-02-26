"""
Camera Auto-Detection Test
Test untuk memverifikasi deteksi kamera otomatis
"""

from camera_detector import CameraDetector, open_camera_with_settings
import cv2
import time

def test_camera_detection():
    """Test camera detection"""
    print("\n" + "="*60)
    print("🎥 CAMERA AUTO-DETECTION TEST")
    print("="*60)
    
    # Create detector
    detector = CameraDetector()
    
    # List all cameras
    detector.list_all_cameras()
    
    # Get best camera
    camera_idx = detector.prioritize_external_camera()
    
    if camera_idx is None:
        print("❌ No cameras found!")
        return False
    
    # Open camera
    print("\n🔧 Opening camera...")
    cap = open_camera_with_settings(camera_idx, width=1280, height=720, fps=30)
    
    if cap is None:
        print("❌ Failed to open camera")
        return False
    
    print("✅ Camera opened successfully!")
    
    # Test capture
    print("\n📸 Testing video capture (5 frames)...")
    for i in range(5):
        ret, frame = cap.read()
        if ret:
            h, w, _ = frame.shape
            print(f"   Frame {i+1}: {w}x{h} pixels - OK")
            time.sleep(0.1)
        else:
            print(f"   Frame {i+1}: FAILED")
            cap.release()
            return False
    
    print("\n✅ All tests passed!")
    
    # Display camera info
    print("\n📋 Final Camera Info:")
    print(f"   Index: {camera_idx}")
    print(f"   Type: {'🔌 External' if camera_idx > 0 else '💻 Built-in'}")
    print(f"   Info: {detector.camera_info[camera_idx]}")
    
    # Close camera
    cap.release()
    print("\n✅ Test completed successfully!\n")
    
    return True


if __name__ == "__main__":
    test_camera_detection()
