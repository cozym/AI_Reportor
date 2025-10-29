# backend/main.py
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import mammoth  # DOCX → HTML 변환용
import tempfile
from docx import Document  # DOCX 텍스트 추출용

app = FastAPI()

# CORS 허용 (Streamlit과 연동용)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/convert-docx")
async def convert_docx(file: UploadFile = File(...)):
    """DOCX를 HTML로 변환하여 반환"""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(await file.read())
            tmp.flush()

            with open(tmp.name, "rb") as docx_file:
                result = mammoth.convert_to_html(docx_file)
                html = result.value  # HTML 문자열
                messages = result.messages  # 변환 중 메시지

        return JSONResponse({"html": html, "messages": [str(m) for m in messages]})

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(await file.read())
            tmp.flush()
            doc = Document(tmp.name)
            text = "\n".join([para.text for para in doc.paragraphs])
        return JSONResponse({"text": text})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)