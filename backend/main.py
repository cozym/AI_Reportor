# backend/main.py
from fastapi import FastAPI, File, UploadFile, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import mammoth  # DOCX → HTML 변환용
import tempfile
import subprocess
from docx import Document  # DOCX 텍스트 추출용
import os, json, re
from llm_api import extract_template_from_html, call_llm  # LLM 연동 함수
from dotenv import load_dotenv

app = FastAPI()


load_dotenv()  # .env 파일 자동 로드
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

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
    """DOCX에서 텍스트 추출하여 반환"""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(await file.read())
            tmp.flush()
            doc = Document(tmp.name)
            text = "\n".join([para.text for para in doc.paragraphs])
        return JSONResponse({"text": text})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    

@app.post("/extract-template")
async def extract_template_api(html: str = Body(..., embed=True)):
    """HTML에서 템플릿 양식 추출하여 반환"""
    try:
        llm_response = extract_template_from_html(
            html_content=html,
            prompt_template_path="prompts/extract_template.txt",
            api_key=OPENAI_API_KEY
        )
        # 응답에서 JSON 부분만 추출
        match = re.search(r"\{.*\}", llm_response, re.DOTALL)
        if match:
            template_json = json.loads(match.group())
            return JSONResponse({"template": template_json})
        else:
            return JSONResponse({"error": "LLM 응답에서 JSON 추출 실패"}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    

@app.post("/generate-report")
async def generate_report_api(data: dict = Body(...)):
    try:
        with open("prompts/generate_report.txt", "r", encoding="utf-8") as f:
            prompt_template = f.read()
        prompt = prompt_template.format(
            purpose=data.get("purpose", ""),
            structure=data.get("structure", ""),
            tone=data.get("tone", ""),
            style=data.get("style", ""),
            contents=data.get("contents", "")
        )
        report = call_llm(prompt, api_key=OPENAI_API_KEY)
        return JSONResponse({"report": report})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    

@app.post("/html-to-docx")
async def html_to_docx_api(data: dict = Body(...)):
    html = data.get("html", "")
    # 임시 HTML 파일 생성
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8") as html_file:
        html_file.write(html)
        html_file.flush()
        html_path = html_file.name

    # 임시 DOCX 파일 경로
    docx_file = tempfile.NamedTemporaryFile(delete=False, suffix=".docx")
    docx_path = docx_file.name
    docx_file.close()

    # pandoc 변환 실행
    try:
        subprocess.run(
            ["pandoc", html_path, "-o", docx_path],
            check=True
        )
        return FileResponse(docx_path, filename="report.docx", media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)