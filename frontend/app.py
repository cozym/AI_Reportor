# frontend/app.py
import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000/convert-docx"

st.set_page_config(page_title="DOCX Report Viewer", layout="wide")

st.title("📝 DOCX 보고서 미리보기 & 편집기 (MVP)")

uploaded_file = st.file_uploader("DOCX 파일을 업로드하세요", type=["docx"])

if uploaded_file:
    with st.spinner("문서를 변환 중입니다..."):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        response = requests.post(BACKEND_URL, files=files)

    if response.status_code == 200:
        data = response.json()
        html_content = data.get("html", "")
        st.markdown("### 🔍 변환된 문서 (편집 가능)")
        
        # HTML 편집기 영역
        edited_html = st.text_area("HTML 편집", html_content, height=400)

        # 미리보기
        st.markdown("### 📄 실시간 미리보기")
        st.markdown(edited_html, unsafe_allow_html=True)

        # 나중에 저장 기능 연결 예정
        st.info("이후 DOCX/PDF로 내보내는 기능이 추가될 예정입니다.")
    else:
        st.error(f"서버 오류: {response.text}")
