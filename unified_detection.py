"""
Unified Face Recognition & Pose Detection System
Menggabungkan deteksi wajah dan analisis pose untuk monitoring ujian
"""

import cv2
import torch
import torch.nn as nn
import json
import time
import os
import math
from PIL import Image
from torchvision import transforms
from facenet_pytorch import InceptionResnetV1, MTCNN
import mediapipe as mp
from camera_detector import CameraDetector, open_camera_with_settings

# =========================
# CONFIG
# =========================
MODEL_PATH = "models/config_82_best.pth"
POSE_MODEL_PATH = "models/pose_landmarker_heavy.task"
CLASS_NAMES_PATH = "class_names.json"
CONFIDENCE_THRESHOLD = 0.7
SHOULDER_LINE_LENGTH_THRESHOLD = 80  # Panjang garis bahu < 80px = Shoulder drop (keturunan bahu)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"🔧 Using device: {DEVICE}")

# =========================
# SETUP LOGGING
# =========================
os.makedirs("logs/captures", exist_ok=True)
LOG_FILE = "logs/cheating_log.json"

# =========================
# LOAD CLASS NAMES
# =========================
with open(CLASS_NAMES_PATH, "r") as f:
    CLASS_NAMES = json.load(f)

NUM_CLASSES = len(CLASS_NAMES)

# =========================
# FACE RECOGNITION MODEL
# =========================
class FaceNetClassifier(nn.Module):
    def __init__(self, num_classes, dropout_p=0.0):
        super().__init__()
        self.backbone = InceptionResnetV1(
            pretrained="vggface2",
            classify=False
        )
        self.backbone.logits = None
        self.dropout = nn.Dropout(dropout_p)
        self.fc = nn.Linear(512, num_classes)

    def forward(self, x):
        x = self.backbone(x)
        x = self.dropout(x)
        return self.fc(x)


# Load Face Recognition Model
face_model = FaceNetClassifier(NUM_CLASSES)
face_model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
face_model.to(DEVICE)
face_model.eval()
print("✅ Face Recognition Model loaded")

# Face Detector (MTCNN)
mtcnn = MTCNN(keep_all=True, device=DEVICE)
print("✅ Face Detector (MTCNN) loaded")

# Face Transform
face_transform = transforms.Compose([
    transforms.Resize((160, 160)),
    transforms.ToTensor(),
    transforms.Normalize([0.5]*3, [0.5]*3)
])

# =========================
# POSE DETECTION MODEL
# =========================
BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

pose_options = PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=POSE_MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_poses=5
)

pose_landmarker = PoseLandmarker.create_from_options(pose_options)
print("✅ Pose Landmarker loaded")

# =========================
# UTILITY FUNCTIONS
# =========================
def shoulder_angle(lx, ly, rx, ry):
    """Hitung sudut shoulder dari koordinat"""
    return abs(math.degrees(math.atan2(ry - ly, rx - lx)))


def shoulder_line_length(lx, ly, rx, ry):
    """Hitung panjang garis bahu (distance antara left dan right shoulder)"""
    return math.sqrt((rx - lx)**2 + (ry - ly)**2)


def recognize_face(face_img):
    """Recognise wajah dari crop image"""
    try:
        face_pil = Image.fromarray(face_img)
        face_tensor = face_transform(face_pil).unsqueeze(0).to(DEVICE)
        
        with torch.no_grad():
            logits = face_model(face_tensor)
            probs = torch.softmax(logits, dim=1)
            conf, idx = torch.max(probs, dim=1)
        
        confidence = conf.item()
        name = CLASS_NAMES[idx.item()]
        
        return name, confidence
    except Exception as e:
        print(f"⚠️ Error recognizing face: {e}")
        return "UNKNOWN", 0.0


def calculate_cheating_duration(frame_count):
    """Hitung durasi kecurangan dalam detik (asumsi 30 fps)"""
    return frame_count / 30.0


def get_average_confidence(confidences):
    """Hitung rata-rata confidence"""
    return sum(confidences) / len(confidences) if confidences else 0.0


def get_camera_index():
    """Deteksi dan prioritaskan kamera external secara otomatis"""
    detector = CameraDetector()
    detector.list_all_cameras()
    
    camera_idx = detector.prioritize_external_camera()
    return camera_idx if camera_idx is not None else None


def open_camera(index):
    """Buka kamera dengan setting optimal"""
    cap = open_camera_with_settings(
        index,
        width=1280,
        height=720,
        fps=30
    )
    return cap if cap and cap.isOpened() else None


# =========================
# MAIN DETECTION LOOP
# =========================
print("\n" + "="*50)
print("🎥 UNIFIED FACE & POSE DETECTION SYSTEM")
print("="*50)
print("Tekan 'Q' untuk keluar")
print("="*50 + "\n")

# Initialize Camera
cam_idx = get_camera_index()
if cam_idx is None:
    raise RuntimeError("❌ Tidak ada kamera yang terdeteksi")

cap = open_camera(cam_idx)
if cap is None:
    raise RuntimeError("❌ Gagal membuka kamera")

# Logging
logs = []
frame_idx = 0
cheating_tracker = {}  # {person_name: {'start_frame': X, 'confidences': [], 'captures': []}}

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Gagal membaca frame")
            break

        frame_idx += 1
        h, w, _ = frame.shape

        # ==================
        # POSE DETECTION
        # ==================
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )
        pose_result = pose_landmarker.detect_for_video(mp_image, frame_idx)

        suspicious_persons = []  # Untuk tracking pose mencurigakan

        if pose_result.pose_landmarks:
            for person_id, landmarks in enumerate(pose_result.pose_landmarks):
                # Get shoulder landmarks (index 11=left, 12=right)
                left_shoulder = landmarks[11]
                right_shoulder = landmarks[12]
                
                lx = int(left_shoulder.x * w)
                ly = int(left_shoulder.y * h)
                rx = int(right_shoulder.x * w)
                ry = int(right_shoulder.y * h)

                # Calculate shoulder line length (panjang garis bahu)
                shoulder_length = shoulder_line_length(lx, ly, rx, ry)
                
                # Draw pose on frame
                cv2.circle(frame, (lx, ly), 6, (0, 255, 255), -1)
                cv2.circle(frame, (rx, ry), 6, (0, 255, 255), -1)
                cv2.line(frame, (lx, ly), (rx, ry), (255, 0, 0), 3)

                # Display shoulder line length with color indicator
                color = (0, 0, 255) if shoulder_length < SHOULDER_LINE_LENGTH_THRESHOLD else (0, 255, 0)
                cv2.putText(
                    frame,
                    f"Shoulder Length: {shoulder_length:.1f}px",
                    (lx - 100, ly - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

                # Check if shoulder drop detected (line length < threshold = bahu turun/mendekat)
                if shoulder_length < SHOULDER_LINE_LENGTH_THRESHOLD:
                    suspicious_persons.append({
                        'person_id': person_id,
                        'shoulder_length': shoulder_length,
                        'left_shoulder': (lx, ly),
                        'right_shoulder': (rx, ry),
                        'face_region': {
                            'x1': max(0, lx - 100),
                            'y1': max(0, ly - 200),
                            'x2': min(w, lx + 100),
                            'y2': min(h, ly + 50)
                        }
                    })
                    
                    # Draw warning box - RED when shoulder drop detected
                    cv2.rectangle(frame, (lx-100, ly-150), (lx+100, ly+50), (0, 0, 255), 3)
                    cv2.putText(
                        frame,
                        f"SHOULDER DROP (Length: {shoulder_length:.1f}px < {SHOULDER_LINE_LENGTH_THRESHOLD}px)",
                        (lx - 150, ly - 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 0, 255),
                        2
                    )
                else:
                    # Draw normal box - GREEN when shoulder normal
                    cv2.rectangle(frame, (lx-100, ly-150), (lx+100, ly+50), (0, 255, 0), 2)
                    cv2.putText(
                        frame,
                        "NORMAL POSTURE",
                        (lx - 80, ly - 120),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2
                    )

        # ==================
        # FACE RECOGNITION (HANYA AKTIF JIKA ADA SHOULDER DROP)
        # ==================
        if suspicious_persons:  # ONLY activate face recognition if shoulder drop detected
            img_pil = Image.fromarray(rgb)
            boxes, _ = mtcnn.detect(img_pil)

            if boxes is not None:
                for i, box in enumerate(boxes):
                    x1, y1, x2, y2 = map(int, box)
                    
                    # Ensure valid coordinates
                    x1, x2 = max(0, x1), min(w, x2)
                    y1, y2 = max(0, y1), min(h, y2)

                    face_crop = rgb[y1:y2, x1:x2]
                    if face_crop.size == 0:
                        continue

                    # Recognize face
                    name, confidence = recognize_face(face_crop)

                    # Draw bounding box
                    color = (0, 255, 0) if name != "UNKNOWN" else (0, 0, 255)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

                    # Draw label
                    label = f"{name} ({confidence:.2f})"
                    cv2.putText(
                        frame,
                        label,
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        color,
                        2
                    )

                    # Check if face is in suspicious pose region
                    is_suspicious = False
                    for suspicious in suspicious_persons:
                        sus_lx, sus_ly = suspicious['left_shoulder']
                        sus_rx, sus_ry = suspicious['right_shoulder']
                        
                        # Check if face is near suspicious shoulder
                        if (x1 < sus_lx < x2 or x1 < sus_rx < x2) and (y1 < sus_ly < y2 or y1 < sus_ry < y2):
                            is_suspicious = True
                            
                            # Save capture and log
                            ts = time.strftime("%Y-%m-%d_%H-%M-%S")
                            img_path = f"logs/captures/{name}_{ts}.jpg"
                            cv2.imwrite(img_path, frame[y1:y2, x1:x2])
                            
                            # Track cheating duration dan confidence
                            if name not in cheating_tracker:
                                cheating_tracker[name] = {
                                    'start_frame': frame_idx,
                                    'last_frame': frame_idx,
                                    'confidences': [confidence],
                                    'captures': [img_path],
                                    'shoulder_lengths': [suspicious['shoulder_length']]
                                }
                            else:
                                cheating_tracker[name]['last_frame'] = frame_idx
                                cheating_tracker[name]['confidences'].append(confidence)
                                cheating_tracker[name]['captures'].append(img_path)
                                cheating_tracker[name]['shoulder_lengths'].append(suspicious['shoulder_length'])
                            
                            # Calculate stats
                            duration_frames = frame_idx - cheating_tracker[name]['start_frame']
                            duration_seconds = calculate_cheating_duration(duration_frames)
                            avg_confidence = get_average_confidence(cheating_tracker[name]['confidences'])
                            min_shoulder_length = min(cheating_tracker[name]['shoulder_lengths'])
                            
                            log_entry = {
                                "timestamp": ts,
                                "person_name": name,
                                "current_confidence": confidence,
                                "average_confidence": avg_confidence,
                                "confidence_count": len(cheating_tracker[name]['confidences']),
                                "cheating_duration_seconds": duration_seconds,
                                "cheating_frames": duration_frames,
                                "shoulder_length": suspicious['shoulder_length'],
                                "min_shoulder_length": min_shoulder_length,
                                "capture_path": img_path,
                                "total_captures": len(cheating_tracker[name]['captures']),
                                "status": "CHEATING DETECTED"
                            }
                            logs.append(log_entry)
                            
                            print(f"🚨 CHEATING DETECTED: {name}")
                            print(f"   Duration: {duration_seconds:.2f}s ({duration_frames} frames)")
                            print(f"   Current Confidence: {confidence:.4f}")
                            print(f"   Average Confidence: {avg_confidence:.4f}")
                            print(f"   Shoulder Length: {suspicious['shoulder_length']:.1f}px")
        else:
            # Face recognition disabled - display info
            cv2.putText(
                frame,
                "Face Recognition: INACTIVE (waiting for shoulder drop)",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (100, 100, 100),
                2
            )

        # ==================
        # DISPLAY INFO
        # ==================
        info_text = f"Frame: {frame_idx} | Suspicious Poses: {len(suspicious_persons)}"
        cv2.putText(
            frame,
            info_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("Unified Face & Pose Detection", frame)

        # Exit on Q
        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("\n⏹️  Stopping detection...")
            break

except KeyboardInterrupt:
    print("\n⏹️  Interrupted by user")

finally:
    # =========================
    # CLEANUP
    # =========================
    cap.release()
    pose_landmarker.close()
    cv2.destroyAllWindows()
    
    # Save logs
    if logs:
        with open(LOG_FILE, "w") as f:
            json.dump(logs, f, indent=2)
        print(f"\n💾 {len(logs)} detections saved to {LOG_FILE}")
    else:
        print("\n✅ No suspicious activities detected")
    
    print("👋 Detection system stopped")
