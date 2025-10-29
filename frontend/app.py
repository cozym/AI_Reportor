import streamlit as st
import requests

BACKEND_URL = "http://127.0.0.1:8000/convert-docx"
TEXT_API_URL = "http://127.0.0.1:8000/extract-text"
TEMPLATE_API_URL = "http://127.0.0.1:8000/extract-template"


st.set_page_config(page_title="DOCX Report Viewer", layout="wide")
st.title("📝 DOCX 보고서 미리보기 & 편집기 (MVP)")

tab1, tab2, tab3 = st.tabs(["파일 업로드(HTML)", "파일 업로드(텍스트)", "직접 입력"])

# 세션 상태에 내용 저장
if "contents" not in st.session_state:
    st.session_state.contents = []
if "templates" not in st.session_state:
    st.session_state.templates = []

with tab1:
    uploaded_file = st.file_uploader("DOCX 파일을 업로드하세요", type=["docx"])
    if uploaded_file:
        with st.spinner("문서를 변환 중입니다..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            response = requests.post(BACKEND_URL, files=files)
        if response.status_code == 200:
            data = response.json()
            html_content = data.get("html", "")
            st.markdown("### 🔍 변환된 문서 (편집 가능)")
            edited_html = st.text_area("HTML 편집", html_content, height=400)
            if st.button("이 내용 저장하기", key="save_file_content"):
                st.session_state.contents.append(edited_html)
                st.success("파일에서 추출한 내용이 저장되었습니다.")

            # 양식 추출 버튼 및 결과 표시
            if st.button("양식 추출", key="extract_template"):
                with st.spinner("양식 추출 중..."):
                    template_response = requests.post(TEMPLATE_API_URL, json={"html": edited_html})
                if template_response.status_code == 200:
                    template = template_response.json().get("template", {})
                    st.markdown("### 📋 추출된 양식 (임시)")
                    st.json(template)
                    st.session_state.templates.append(template)
                    st.success("양식이 저장되었습니다.")
                else:
                    st.error(f"양식 추출 실패: {template_response.text}")
            
            # 양식 목록 확인 및 선택
            if st.session_state.templates:
                template_names = [tpl.get("name", f"템플릿 {i+1}") for i, tpl in enumerate(st.session_state.templates)]
                selected_idx = st.selectbox("저장된 양식 선택", range(len(template_names)), format_func=lambda i: template_names[i])
                selected_template = st.session_state.templates[selected_idx]
                st.markdown("### 선택된 양식")
                st.json(selected_template)
            
            st.markdown("### 📄 실시간 미리보기")
            st.markdown(edited_html, unsafe_allow_html=True)
        else:
            st.error(f"서버 오류: {response.text}")

with tab2:
    uploaded_file2 = st.file_uploader("DOCX 파일을 업로드하세요 (텍스트 추출)", type=["docx"], key="text_uploader")
    if uploaded_file2:
        with st.spinner("문서에서 텍스트 추출 중..."):
            files = {"file": (uploaded_file2.name, uploaded_file2.getvalue(), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            response = requests.post(TEXT_API_URL, files=files)
        if response.status_code == 200:
            data = response.json()
            text_content = data.get("text", "")
            st.markdown("### 📄 추출된 텍스트")
            edited_text = st.text_area("텍스트 편집", text_content, height=400, key="text_edit_area")
            if st.button("이 텍스트 저장하기", key="save_text_content"):
                st.session_state.contents.append(edited_text)
                st.success("텍스트가 저장되었습니다.")
        else:
            st.error(f"서버 오류: {response.text}")

with tab3:
    manual_content = st.text_area("직접 입력", "", height=200, key="manual_input_area")
    if st.button("입력 내용 저장", key="save_manual_content_tab3"):
        if manual_content.strip():
            st.session_state.contents.append(manual_content)
            st.success("직접 입력한 내용이 저장되었습니다.")

st.markdown("## 🗂️ 저장된 모든 내용")
for idx, content in enumerate(st.session_state.contents, 1):
    st.write(f"**{idx}.**")
    st.write(content)

# LLM 입력값으로 활용
if st.button("LLM 입력값으로 사용하기"):
    llm_input = "\n\n".join(st.session_state.contents)
    st.info("LLM 입력값이 준비되었습니다.")
    st.code(llm_input)