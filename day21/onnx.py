import io

import numpy as np
import onnxruntime as ort
import uvicorn
from fastapi import FastAPI, UploadFile
from PIL import Image, ImageOps

app = FastAPI()

session = ort.InferenceSession("best.onnx")
model_name = session.get_inputs()[0].name  # ONNX 런타임 입력 텐서 이름 추출


@app.post("/onnx")  # 자바: 타입 변수명 / 파이썬: 변수명: 타입
async def onnx(file: UploadFile):  # UploadFile 타입의 객체로 비동기 처리
    # 1) 이미지 읽기
    image_bytes = await file.read()
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    orig_w, orig_h = img.size

    # 2) 640x640 으로 비율 유지 + 회색(114) 패딩
    img = ImageOps.pad(img, (640, 640), color=(114, 114, 114))

    # 원본 좌표로 되돌리기 위한 비율·패딩 값
    r = min(640 / orig_w, 640 / orig_h)
    pad_x = (640 - orig_w * r) / 2
    pad_y = (640 - orig_h * r) / 2

    # 3) 텐서 변환
    img = np.array(img, dtype=np.float32) / 255.0  # (H, W, C), 0~255 -> 0~1
    img = np.transpose(img, (2, 0, 1))             # (C, H, W)
    tensor = np.expand_dims(img, axis=0)           # (N, C, H, W)

    # 4) 추론
    preds = session.run(None, {model_name: tensor})[0][0]

    detections = []
    for row in preds:
        score = float(row[4])     # 탐지 신뢰도 점수
        class_id = int(row[5])    # 탐지 클래스 번호 (0: helmet)
        if score >= 0.5 and class_id == 0:
            # 640x640 좌표 -> 원본 사진 좌표
            x1 = int((row[0] - pad_x) / r)  # 좌측 상단 X
            y1 = int((row[1] - pad_y) / r)  # 좌측 상단 Y
            x2 = int((row[2] - pad_x) / r)  # 우측 하단 X
            y2 = int((row[3] - pad_y) / r)  # 우측 하단 Y
            detections.append({
                "신뢰도": round(score, 4),
                "좌표": [x1, y1, x2, y2],
            })

    # 5) 반환
    return {
        "탐지개수": len(detections),
        "탐지목록": detections,
    }


# 라우트가 모두 정의된 뒤에 서버 실행 (파일 맨 아래)
if __name__ == "__main__":
    uvicorn.run("onnx:app", host="127.0.0.1", port=8000, reload=True)
