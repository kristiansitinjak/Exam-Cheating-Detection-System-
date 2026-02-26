"""
Flask Web App untuk Unified Face & Pose Detection
Streaming video realtime dengan deteksi curang
"""

from flask import Flask, render_template, Response, jsonify, send_file
import cv2
import torch
import torch.nn as nn
import json
import time
import os
import math
import threading
from PIL import Image
from torchvision import transforms
from facenet_pytorch import InceptionResnetV1, MTCNN
import mediapipe as mp
from io import BytesIO
from datetime import datetime
from camera_detector import CameraDetector, open_camera_with_settings

# =========================
# FLASK SETUP
# =========================
app = Flask(__name__, template_folder=".", static_folder="static")

# =========================
# CONFIG
# =========================
MODEL_PATH = "models/config_82_best.pth"
POSE_MODEL_PATH = "models/pose_landmarker_heavy.task"
CLASS_NAMES_PATH = "class_names.json"
CONFIDENCE_THRESHOLD = 0.7
SHOULDER_LINE_LENGTH_THRESHOLD = 130  # Panjang garis bahu < 80px = Shoulder drop (keturunan bahu)
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

print(f"🔧 Using device: {DEVICE}")

# =========================
# SETUP LOGGING DIRECTORY
# =========================
os.makedirs("logs/captures", exist_ok=True)
os.makedirs("logs", exist_ok=True)
print("✅ Logging directories ready")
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


face_model = FaceNetClassifier(NUM_CLASSES)
face_model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
face_model.to(DEVICE)
face_model.eval()
print("✅ Face Recognition Model loaded")

mtcnn = MTCNN(keep_all=True, device=DEVICE)
print("✅ Face Detector (MTCNN) loaded")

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
# GLOBAL VARIABLES
# =========================
camera = None
detection_enabled = True
logs = []
frame_idx = 0
detection_stats = {
    "total_frames": 0,
    "detections": 0,
    "last_detection": None,
    "detected_persons": set()
}

# Tracking cheating duration dan confidence per person
cheating_tracker = {}  # {person_name: {'start_frame': X, 'confidences': [], 'captures': []}}


# =========================
# UTILITY FUNCTIONS
# =========================
def shoulder_angle(lx, ly, rx, ry):
    """Hitung sudut shoulder"""
    return abs(math.degrees(math.atan2(ry - ly, rx - lx)))


def shoulder_line_length(lx, ly, rx, ry):
    """Hitung panjang garis bahu (distance antara left dan right shoulder)"""
    return math.sqrt((rx - lx)**2 + (ry - ly)**2)


def recognize_face(face_img):
    """Recognise wajah"""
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


def init_camera(camera_index=0):
    """Initialize camera"""
    global camera
    cap = open_camera_with_settings(camera_index, width=1280, height=720, fps=30)
    
    if cap:
        camera = cap
        return True
    return False


def auto_detect_camera():
    """Auto-detect dan prioritaskan kamera external"""
    detector = CameraDetector()
    detector.list_all_cameras()
    return detector.prioritize_external_camera()


def calculate_cheating_duration(frame_count):
    """Hitung durasi kecurangan dalam detik (asumsi 30 fps)"""
    return frame_count / 30.0  # 30 fps


def get_average_confidence(confidences):
    """Hitung rata-rata confidence"""
    return sum(confidences) / len(confidences) if confidences else 0.0


def process_frame(frame):
    """Process frame dengan detection"""
    global frame_idx, logs, detection_stats
    
    frame_idx += 1
    detection_stats["total_frames"] += 1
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

    suspicious_persons = []

    if pose_result.pose_landmarks:
        for person_id, landmarks in enumerate(pose_result.pose_landmarks):
            left_shoulder = landmarks[11]
            right_shoulder = landmarks[12]
            
            lx = int(left_shoulder.x * w)
            ly = int(left_shoulder.y * h)
            rx = int(right_shoulder.x * w)
            ry = int(right_shoulder.y * h)

            # Calculate shoulder line length (panjang garis bahu)
            shoulder_length = shoulder_line_length(lx, ly, rx, ry)

            # Draw pose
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

            # Check if shoulder drop detected (line length < threshold)
            if shoulder_length < SHOULDER_LINE_LENGTH_THRESHOLD:
                suspicious_persons.append({
                    'person_id': person_id,
                    'shoulder_length': shoulder_length,
                    'left_shoulder': (lx, ly),
                    'right_shoulder': (rx, ry)
                })
                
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
                # Draw normal box - GREEN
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
    if suspicious_persons:  # ONLY activate if shoulder drop detected
        img_pil = Image.fromarray(rgb)
        boxes, _ = mtcnn.detect(img_pil)

        if boxes is not None:
            for i, box in enumerate(boxes):
                x1, y1, x2, y2 = map(int, box)
                x1, x2 = max(0, x1), min(w, x2)
                y1, y2 = max(0, y1), min(h, y2)

                face_crop = rgb[y1:y2, x1:x2]
                if face_crop.size == 0:
                    continue

                name, confidence = recognize_face(face_crop)

                color = (0, 255, 0) if name != "UNKNOWN" else (0, 0, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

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

                # =============================================
                # LANGSUNG SIMPAN CAPTURE saat face recognition aktif
                # =============================================
                os.makedirs("logs/captures", exist_ok=True)
                ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")[:-3]
                
                # Initialize tracker untuk person ini jika belum ada
                if name not in cheating_tracker:
                    cheating_tracker[name] = {
                        'start_frame': frame_idx,
                        'last_frame': frame_idx,
                        'confidences': [confidence],
                        'captures': [],
                        'shoulder_lengths': []
                    }
                else:
                    cheating_tracker[name]['last_frame'] = frame_idx
                    cheating_tracker[name]['confidences'].append(confidence)
                
                # Add shoulder length jika ada
                for suspicious in suspicious_persons:
                    cheating_tracker[name]['shoulder_lengths'].append(suspicious['shoulder_length'])
                
                # SIMPAN CAPTURE GAMBAR - hanya bounding box
                img_path = f"logs/captures/{name}_{ts}.jpg"
                try:
                    # Crop dan simpan hanya bounding box
                    capture_img = frame[y1:y2, x1:x2].copy()
                    if capture_img.size > 0:
                        success = cv2.imwrite(img_path, capture_img)
                        if success:
                            cheating_tracker[name]['captures'].append(img_path)
                            print(f"✅ Capture saved: {img_path} ({capture_img.shape[0]}x{capture_img.shape[1]}px)")
                        else:
                            print(f"❌ Failed to save: {img_path}")
                    else:
                        print(f"⚠️ Empty crop area for {name}")
                except Exception as e:
                    print(f"❌ Error saving capture: {e}")
                
                # Calculate stats
                duration_frames = frame_idx - cheating_tracker[name]['start_frame']
                duration_seconds = calculate_cheating_duration(duration_frames)
                avg_confidence = get_average_confidence(cheating_tracker[name]['confidences'])
                min_shoulder_length = min(cheating_tracker[name]['shoulder_lengths']) if cheating_tracker[name]['shoulder_lengths'] else 0
                
                # Create log entry
                log_entry = {
                    "timestamp": ts,
                    "person_name": name,
                    "current_confidence": round(confidence, 4),
                    "average_confidence": round(avg_confidence, 4),
                    "confidence_count": len(cheating_tracker[name]['confidences']),
                    "cheating_duration_seconds": round(duration_seconds, 2),
                    "cheating_frames": duration_frames,
                    "shoulder_length": round(min_shoulder_length, 1),
                    "capture_path": img_path,
                    "status": "CHEATING DETECTED"
                }
                logs.append(log_entry)
                detection_stats["detections"] += 1
                detection_stats["last_detection"] = ts
                detection_stats["detected_persons"].add(name)
                
                print(f"🚨 CHEATING DETECTED: {name}")
                print(f"   Confidence: {confidence:.4f} (Avg: {avg_confidence:.4f})")
                print(f"   Duration: {duration_seconds:.2f}s ({duration_frames} frames)")
                
                # Display on frame
                display_text = [
                    f"🚨 CHEATING: {name}",
                    f"Conf: {confidence:.2%}",
                    f"Captured! ✅"
                ]
                y_offset = y1 - 50
                for i, text in enumerate(display_text):
                    cv2.putText(
                        frame,
                        text,
                        (x1, y_offset - (i*25)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 0, 255),
                        2
                    )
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

    # Info
    info_text = f"Frame: {frame_idx} | Suspicious: {len(suspicious_persons)} | Detection: {detection_stats['detections']}"
    cv2.putText(
        frame,
        info_text,
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    return frame


def gen_frames():
    """Generator untuk streaming video"""
    global camera, detection_enabled
    
    # Auto-detect camera
    camera_idx = auto_detect_camera()
    if camera_idx is None:
        print("❌ No cameras found")
        return
    
    if not init_camera(camera_idx):
        print("❌ Failed to initialize camera")
        return
    
    while True:
        if camera is None or not camera.isOpened():
            break
            
        success, frame = camera.read()
        if not success:
            break

        if detection_enabled:
            frame = process_frame(frame)

        _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        frame_bytes = buffer.tobytes()
        
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n'
               b'Content-Length: ' + str(len(frame_bytes)).encode() + b'\r\n\r\n' + 
               frame_bytes + b'\r\n')


# =========================
# ROUTES
# =========================
@app.route("/")
def index():
    """Halaman utama"""
    return render_template("web_index.html")


@app.route("/video_feed")
def video_feed():
    """Video streaming"""
    return Response(
        gen_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )


@app.route("/api/stats")
def get_stats():
    """API untuk statistik"""
    return jsonify({
        "total_frames": detection_stats["total_frames"],
        "detections": detection_stats["detections"],
        "last_detection": detection_stats["last_detection"],
        "detected_persons": list(detection_stats["detected_persons"]),
        "detection_enabled": detection_enabled
    })


@app.route("/api/logs")
def get_logs():
    """API untuk logs"""
    return jsonify(logs)


@app.route("/api/detection/toggle", methods=["POST"])
def toggle_detection():
    """Toggle detection on/off"""
    global detection_enabled
    detection_enabled = not detection_enabled
    print(f"Detection {'enabled' if detection_enabled else 'disabled'}")
    return jsonify({"detection_enabled": detection_enabled})


@app.route("/api/logs/export")
def export_logs():
    """Export logs sebagai JSON"""
    if not logs:
        return jsonify({"message": "No logs to export"})
    
    # Save to file
    os.makedirs("logs", exist_ok=True)
    log_file = f"logs/cheating_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(log_file, "w") as f:
        json.dump(logs, f, indent=2)
    
    return jsonify({
        "message": "Logs exported",
        "file": log_file,
        "count": len(logs)
    })


@app.route("/api/logs/clear", methods=["POST"])
def clear_logs():
    """Clear logs"""
    global logs, detection_stats
    logs = []
    detection_stats["detections"] = 0
    detection_stats["last_detection"] = None
    detection_stats["detected_persons"].clear()
    return jsonify({"message": "Logs cleared"})


@app.route("/logs/captures/<filename>")
def serve_capture(filename):
    """Serve capture images"""
    try:
        capture_path = os.path.join("logs/captures", filename)
        if os.path.exists(capture_path):
            return send_file(capture_path, mimetype='image/jpeg')
        else:
            print(f"⚠️ Capture not found: {capture_path}")
            return jsonify({"error": "Capture not found"}), 404
    except Exception as e:
        print(f"❌ Error serving capture: {e}")
        return jsonify({"error": str(e)}), 500


# =========================
# ERROR HANDLERS
# =========================
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Not found"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Server error"}), 500


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    try:
        print("\n" + "="*50)
        print("🌐 UNIFIED WEB DETECTION SYSTEM")
        print("="*50)
        print("Starting Flask server...")
        print("Open http://localhost:5000 in your browser")
        print("="*50 + "\n")
        
        app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\n👋 Stopping server...")
    finally:
        if camera is not None:
            camera.release()
        pose_landmarker.close()
        cv2.destroyAllWindows()
