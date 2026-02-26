from flask import Flask, render_template, Response
import cv2
import os
from detection.orchestrator import process_frame

# ===============================
# FLASK INIT (PASTIKAN TEMPLATE)
# ===============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

# ===============================
# CAMERA
# ===============================
camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # CAP_DSHOW → lebih stabil di Windows

def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            break

        frame = process_frame(frame)
        _, buffer = cv2.imencode(".jpg", frame)

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
        )

# ===============================
# ROUTES
# ===============================
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/video_feed")
def video_feed():
    return Response(
        gen_frames(),
        mimetype="multipart/x-mixed-replace; boundary=frame"
    )

# ===============================
# MAIN
# ===============================
if __name__ == "__main__":
    print("📂 Templates:", os.listdir(app.template_folder))  # DEBUG
    app.run(host="0.0.0.0", port=5000, debug=True)