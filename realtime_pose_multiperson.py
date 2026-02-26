import cv2
import mediapipe as mp

# =========================
# CONFIG
# =========================
CAMERA_INDEX = 0
MODEL_PATH = "models/pose_landmarker_heavy.task"

# =========================
# MEDIAPIPE TASKS
# =========================
BaseOptions = mp.tasks.BaseOptions
PoseLandmarker = mp.tasks.vision.PoseLandmarker
PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = PoseLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.VIDEO,
    num_poses=5
)

pose_landmarker = PoseLandmarker.create_from_options(options)

# =========================
# WEBCAM
# =========================
cap = cv2.VideoCapture(CAMERA_INDEX)
if not cap.isOpened():
    raise RuntimeError("❌ Webcam tidak bisa dibuka")

print("🎥 Multi-Person Shoulder Pose Detection (Q untuk keluar)")
frame_idx = 0

# =========================
# LOOP
# =========================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame_idx += 1
    h, w, _ = frame.shape

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )

    result = pose_landmarker.detect_for_video(mp_image, frame_idx)

    if result.pose_landmarks:
        for i, lm in enumerate(result.pose_landmarks):
            ls = lm[11]  # left shoulder
            rs = lm[12]  # right shoulder

            lx, ly = int(ls.x * w), int(ls.y * h)
            rx, ry = int(rs.x * w), int(rs.y * h)

            cv2.circle(frame, (lx, ly), 6, (0, 255, 0), -1)
            cv2.circle(frame, (rx, ry), 6, (0, 255, 0), -1)
            cv2.line(frame, (lx, ly), (rx, ry), (255, 0, 0), 3)

            cv2.putText(
                frame,
                f"Person {i+1}",
                (lx, ly - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )

    cv2.imshow("Pose Shoulder Multi-Person", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
pose_landmarker.close()
cv2.destroyAllWindows()
print("👋 Pose detection stopped")