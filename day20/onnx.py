# 코랩에서 학습한 ONNX 파일 추론하는 FASTAPI 서버

import uvicorn
from fastapi import FastAPI, UploadFile

# 1) 서버 실행
app = FastAPI()
if __name__ == "__main__" :
    uvicorn.run( 'onnx: app', host="127.0.0.1", port=8000, reload=True )
# 2) 업로드 파일 REST
@app.post("/onnx") # 자바: 타입 변수명, # 파이썬 변수명: 타입명
async def onnx( file: UploadFile ) : # UploadFile 타입의 객체로 비동기
    # 1) 업로드된 이미지 가져오기 
    # 2) RGB 변환 또는 리사이징
    # 3) 텐서 타입과 동일한 차원으로 정규화 = ( 1, 3, 32, 32 )
    # 4) ONNX 추론모드
    # 5) 반환
    return '이미지 업로드 성공'