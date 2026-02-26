import cv2
import torch
import torch.nn as nn
import json
from PIL import Image
from torchvision import transforms
from facenet_pytorch import InceptionResnetV1, MTCNN

# =========================
# CONFIG
# =========================
MODEL_PATH = "models/config_82_best.pth"
CLASS_NAMES_PATH = "class_names.json"
CONFIDENCE_THRESHOLD = 0.7
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# =========================
# VARIABEL GLOBAL KAMERA
# =========================
cap = None
current_camera_index = None

# =========================
# LOAD CLASS NAMES
# =========================
with open(CLASS_NAMES_PATH, "r") as f:
    CLASS_NAMES = json.load(f)

NUM_CLASSES = len(CLASS_NAMES)

# =========================
# MODEL (HARUS SAMA DENGAN TRAINING)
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

model = FaceNetClassifier(NUM_CLASSES)
model.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
model.to(DEVICE)
model.eval()

print("✅ Model loaded")

# =========================
# FACE DETECTOR
# =========================
mtcnn = MTCNN(keep_all=True, device=DEVICE)

# =========================
# TRANSFORM
# =========================
transform = transforms.Compose([
    transforms.Resize((160, 160)),
    transforms.ToTensor(),
    transforms.Normalize([0.5]*3, [0.5]*3)
])

# =========================
# FUNGSI MANAJEMEN KAMERA
# =========================
def get_camera_index():
    """Coba deteksi kamera aktif (prioritas: 1, 0, 2)"""
    for idx in [1, 0, 2]:
        test_cap = cv2.VideoCapture(
            idx, cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else 0
        )
        if test_cap.isOpened():
            ret, _ = test_cap.read()
            test_cap.release()
            if ret:
                return idx
    return None


def open_camera(index):
    global cap, current_camera_index
    if cap is not None:
        cap.release()

    backend = cv2.CAP_DSHOW if hasattr(cv2, "CAP_DSHOW") else 0
    cap = cv2.VideoCapture(index, backend)

    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        current_camera_index = index
        print(f"✅ Camera opened at index {index}")
        return True
    else:
        cap = None
        return False


def close_camera():
    global cap
    if cap is not None:
        cap.release()
        cap = None
        print("📷 Camera closed")

# =========================
# INIT KAMERA
# =========================
cam_idx = get_camera_index()
if cam_idx is None:
    raise RuntimeError("❌ Tidak ada kamera yang terdeteksi")

if not open_camera(cam_idx):
    raise RuntimeError("❌ Gagal membuka kamera")

print(f"🎥 Webcam aktif di index {current_camera_index}")
print("Tekan Q untuk keluar")

# =========================
# REALTIME LOOP
# =========================
while True:
    if cap is None or not cap.isOpened():
        print("❌ Kamera terputus")
        break

    ret, frame = cap.read()
    if not ret:
        print("⚠️ Gagal membaca frame")
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img_pil = Image.fromarray(rgb)

    boxes, _ = mtcnn.detect(img_pil)

    if boxes is not None:
        for box in boxes:
            x1, y1, x2, y2 = map(int, box)

            face = rgb[y1:y2, x1:x2]
            if face.size == 0:
                continue

            face_pil = Image.fromarray(face)
            face_tensor = transform(face_pil).unsqueeze(0).to(DEVICE)

            with torch.no_grad():
                logits = model(face_tensor)
                probs = torch.softmax(logits, dim=1)
                conf, idx = torch.max(probs, dim=1)

            confidence = conf.item()
            name = CLASS_NAMES[idx.item()]
            label = f"{name} ({confidence:.2f})"

            color = (0, 255, 0) if name != "UNKNOWN" else (0, 0, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                label,
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

    cv2.imshow("Realtime Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# =========================
# CLEAN EXIT
# =========================
close_camera()
cv2.destroyAllWindows()
print("👋 Webcam closed")