# 홈.py - 앱의 첫 화면입니다. (실행: uv run streamlit run 홈.py)

import os  # 환경 변수를 읽는 도구

import streamlit as st  # 웹 화면을 만드는 도구
from dotenv import load_dotenv  # .env 파일을 읽는 도구

st.set_page_config(page_title="AI 파이썬 학습 도우미", page_icon="🐍")  # 탭 제목과 아이콘

st.title("🐍 AI 파이썬 학습 도우미")  # 큰 제목
st.write("파이썬을 처음 배우는 분을 위한 AI 도우미예요. 왼쪽 메뉴에서 도구를 골라 보세요.")

st.subheader("🧰 5가지 도구")  # 작은 제목
st.markdown(
    """
- **📖 문법 노트**: 파이썬 문법을 짧게 읽고, 예제를 직접 고쳐서 실행해 봐요. (API 키 없이도 돼요)
- **🔍 코드 설명기**: 코드를 붙여넣으면 한 줄씩 쉬운 말로 설명해 줘요.
- **🛠️ 에러 해석기**: 에러 메시지를 붙여넣으면 원인과 고치는 방법을 알려줘요.
- **🎓 AI 튜터**: 궁금한 걸 대화하듯 물어볼 수 있어요.
- **📝 연습문제**: 6가지 주제의 기초 문제 24개를 풀며 자동 채점을 받고, AI에게 새 문제도 받을 수 있어요.
"""
)

st.info(
    "⌨️ input()도 쓸 수 있어요! 코드 아래 **입력값** 칸에 한 줄에 하나씩 적으면 input()이 차례로 받아 가요. "
    "채점할 때는 문제에 정해진 입력값을 쓰고, input 안내 문구는 빼고 print 출력만 비교해요."
)

st.subheader("📚 추천 공부 순서")
st.markdown(
    """
1. **문법 노트 읽기**
2. **기초 문제집 풀기** (연습문제)
3. 막히면 **에러 해석기**
4. 이해가 안 되면 **AI 튜터** 또는 **코드 설명기**
"""
)

st.subheader("🔑 API 키 상태")
load_dotenv()  # .env 파일에서 키를 불러옵니다
api_key = os.environ.get("ANTHROPIC_API_KEY")  # 환경 변수에서 키 꺼내기
if api_key and api_key != "여기에_키_입력":  # 진짜 키가 있으면
    st.success("설정됨")
else:
    st.error("설정 안 됨")
    st.markdown(
        "프로젝트 폴더의 `.env.example` 파일을 복사해서 `.env` 파일을 만들고, "
        "`여기에_키_입력` 자리에 내 API 키를 붙여넣은 뒤 앱을 다시 실행하세요."
    )

# 경고 상자
st.warning("이 앱은 내 컴퓨터에서만 쓰는 학습용이에요. 인터넷에 공개하면 안 돼요! (내 API 키 요금을 다른 사람이 쓸 수 있어요)")
