import io, time
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
from PIL import Image

app = FastAPI(title="African Wildlife Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

model = YOLO("best.onnx", task="detect")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
async def predict(file: UploadFile = File(...), conf: float = 0.25):
    img = Image.open(io.BytesIO(await file.read())).convert("RGB")

    start = time.perf_counter()
    r = model.predict(img, imgsz=640, conf=conf, verbose=False)[0]
    ms = round((time.perf_counter() - start) * 1000, 1)

    detections = [
        {
            "class": r.names[int(b.cls)],
            "confidence": round(float(b.conf), 3),
            "box": [round(v, 1) for v in b.xyxy[0].tolist()],
        }
        for b in r.boxes
    ]
    return {"width": img.width, "height": img.height,
            "inference_ms": ms, "count": len(detections), "detections": detections}