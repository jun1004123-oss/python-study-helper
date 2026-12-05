# 5단계: JSON(정해진 모양의 데이터)과 조건문(if)을 배우는 페이지입니다.
# 탭이 두 개 있어요.
# - 📘 기초 문제집: 미리 준비된 20문제를 풀고, 출력을 비교해 자동으로 채점해요. (basic_tab.py, API 키 없이도 돼요)
# - 🤖 AI 문제: AI가 문제를 JSON으로 내 주면, 내가 코드를 써서 실행해 보고 채점까지 받아요. (이 파일의 아래쪽)

import streamlit as st  # 웹 화면을 만드는 도구

import ai_helper  # AI에게 물어보는 도우미 모듈
import basic_tab  # 기초 문제집 탭을 그리는 모듈
import code_runner  # 내 코드를 실행하는 도우미 모듈

st.set_page_config(page_title="연습문제", page_icon="📝")  # 탭 제목과 아이콘
st.title("📝 연습문제")  # 큰 제목
st.write("기초 문제집을 차근차근 풀거나, AI에게 새 문제를 받아 보세요. 코드를 실행해 보고 채점도 받을 수 있어요.")
st.warning("⚠️ 이 페이지는 내가 쓴 코드를 내 컴퓨터에서 실제로 실행해요. 인터넷에 공개하지 마세요.")

TOPICS = ["변수와 자료형", "조건문", "반복문", "리스트", "함수"]  # 고를 수 있는 주제
LEVELS = ["아주 쉬움", "쉬움", "보통"]  # 고를 수 있는 난이도
STARTER_CODE = "# 여기에 코드를 작성하세요\n"  # 코드 입력칸의 처음 내용

# AI에게 "이 모양의 JSON으로만 답해 줘"라고 알려주는 설계도(스키마)입니다.
PROBLEM_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},  # 문제 제목
        "description": {"type": "string"},  # 문제 설명
        "example_output": {"type": "string"},  # 정답 코드를 실행하면 나오는 출력
        "hint": {"type": "string"},  # 힌트
        "solution": {"type": "string"},  # 정답 코드 (예시)
    },
    "required": ["title", "description", "example_output", "hint", "solution"],  # 꼭 있어야 하는 키
    "additionalProperties": False,  # 다른 키는 넣지 않기
}

# 다시 실행되어도 지워지지 않게 기억 상자(session_state)에 기본값을 넣어 둡니다
defaults = {"problem": None, "saved_code": STARTER_CODE, "run_result": None, "feedback": None}
for key in defaults:  # 딕셔너리의 키를 하나씩 보면서
    if key not in st.session_state:  # 아직 없을 때만
        st.session_state[key] = defaults[key]  # 기본값을 넣습니다


def make_problem(topic, level):
    """AI에게 문제를 JSON으로 받아서 딕셔너리로 돌려줍니다. 실패하면 None."""
    prompt = f"""파이썬 완전 초보자를 위한 연습문제를 하나 만들어 주세요.
- 주제: {topic}
- 난이도: {level}

규칙:
1. input()은 절대 쓰지 않는 문제로 내 주세요. 필요한 값은 코드 안에서 변수에 직접 넣게 해 주세요.
2. 결과를 print()로 화면에 출력하는 문제여야 해요.
3. 파일, 인터넷, 외부 라이브러리는 쓰지 않아요.
4. solution은 15줄 이하의 쉬운 정답 코드이고, 한국어 주석을 달아 주세요.
5. example_output에는 solution을 실행했을 때 나오는 출력을 정확히 그대로 적어 주세요.
6. hint에는 정답 코드를 넣지 말고 생각할 방향만 적어 주세요.
7. 매번 다른 상황(예: 과일 가게, 성적표, 날씨 등)으로 새로운 문제를 만들어 주세요."""
    with st.spinner("AI가 문제를 만드는 중이에요..."):  # 기다리는 동안 표시
        problem = ai_helper.ask_ai_json(prompt, PROBLEM_SCHEMA)  # 딕셔너리 또는 None
    if problem is None:  # 실패했으면 (안내는 ai_helper가 이미 보여줬어요)
        return None
    for key in PROBLEM_SCHEMA["required"]:  # 꼭 있어야 하는 키를 하나씩 확인
        if key not in problem:  # 빠진 키가 있으면
            st.error("문제 모양이 이상해요. '문제 내줘'를 한 번 더 눌러 주세요.")
            return None
    return problem


def grade(problem, code, result):
    """문제, 내 코드, 실행 결과를 AI에게 보내 채점 결과 글(str)을 받아 옵니다. 실패하면 None."""
    if result["timed_out"]:  # 시간 초과였다면
        timed_out_text = "예 (무한 반복 의심)"
    else:
        timed_out_text = "아니요"
    prompt = f"""초보자가 아래 연습문제를 풀었어요. 채점해 주세요.

[문제] {problem["title"]}
{problem["description"]}

[정답일 때 나와야 하는 출력]
{problem["example_output"]}

[학생의 코드]
{code}

[실제 실행 결과]
- 출력: {result["output"] or "(출력 없음)"}
- 에러: {result["error"] or "(에러 없음)"}
- 시간 초과: {timed_out_text}

첫 줄에는 정답이면 "✅ 정답이에요!", 아니면 "❌ 아직 정답이 아니에요"라고만 써 주세요.
그다음 "잘한 점", "고칠 점", "힌트" 제목을 붙여 차례대로 짧게 설명해 주세요.
중요: 정답 코드 전체는 절대 보여주지 마세요. 꼭 필요하면 한두 줄 조각까지만 보여 주세요."""
    with st.spinner("채점하는 중이에요..."):
        return ai_helper.ask_ai(prompt)  # 채점 결과 글 (실패하면 None)


# 입력칸(user_code)의 값은 다른 페이지에 다녀오면 Streamlit이 처음 값으로 되돌려 버려요.
# 그래서 내 코드를 saved_code에 따로 저장해 두고, 입력칸을 그리기 직전에 다시 넣어 줍니다.
def save_code():
    """입력칸의 글자가 바뀔 때마다 saved_code에 복사해 둡니다."""
    st.session_state["saved_code"] = st.session_state["user_code"]


# ===== 탭 두 개 만들기 =====
tab_basic, tab_ai = st.tabs(["📘 기초 문제집", "🤖 AI 문제"])

with tab_basic:  # 이 안에서 그린 것은 첫 번째 탭에 나와요
    basic_tab.show_basic_tab()  # 기초 문제집은 basic_tab.py 에 있어요

# ===== 🤖 AI 문제 탭 =====
# 주의: 이 탭은 꼭 파일의 "맨 마지막"에 있어야 해요.
# 아래의 st.stop()은 그 뒤의 코드를 모두 멈추는데, 기초 문제집 탭은 이미 위에서 다 그려졌으니 괜찮아요.
with tab_ai:
    if not ai_helper.has_api_key():  # AI 문제는 API 키가 있어야 해요
        ai_helper.show_key_help()  # 안내를 보여주고 멈춥니다

    # ----- 1. 주제와 난이도를 고르고 문제 받기 -----
    topic = st.selectbox("주제", TOPICS)
    level = st.radio("난이도", LEVELS, horizontal=True)
    if st.button("문제 내줘", type="primary"):
        new_problem = make_problem(topic, level)
        if new_problem:  # 문제를 잘 받았으면 저장하고, 이전 코드와 결과는 지웁니다
            st.session_state["problem"] = new_problem
            st.session_state["user_code"] = STARTER_CODE
            st.session_state["saved_code"] = STARTER_CODE
            st.session_state["run_result"] = None
            st.session_state["feedback"] = None

    problem = st.session_state["problem"]
    if problem is None:  # 아직 문제가 없으면 안내만 하고 멈춥니다
        st.info("주제와 난이도를 고르고 '문제 내줘' 버튼을 눌러 보세요.")
        st.stop()

    # ----- 2. 문제 보여주기 -----
    st.subheader(f"📌 {problem['title']}")
    st.markdown(problem["description"])
    st.write("**예시 출력** (정답 코드를 실행하면 이렇게 나와요)")
    st.code(problem["example_output"], language=None)
    with st.expander("💡 힌트 보기"):  # 눌러야 펼쳐지는 상자
        st.markdown(problem["hint"])

    # ----- 3. 코드 쓰고 실행하기 -----
    st.caption("이 연습장에서는 input()을 쓸 수 없어요. 필요한 값은 변수에 직접 넣어 주세요.")

    st.session_state["user_code"] = st.session_state["saved_code"]  # 저장해 둔 코드를 입력칸에 넣기
    code = st.text_area("내 코드", key="user_code", height=250, on_change=save_code)  # key로 session_state와 연결
    left, right = st.columns(2)  # 버튼 두 개를 나란히
    run_clicked = left.button("▶️ 실행해 보기")
    grade_clicked = right.button("✅ 채점받기")

    if run_clicked or grade_clicked:  # 둘 중 하나라도 눌렀으면 먼저 실행합니다
        if "input(" in code:  # input()을 썼다면 미리 알려줍니다
            st.warning("input()은 이 연습장에서 쓸 수 없어서 EOFError가 나요. 값을 변수에 직접 넣어 보세요.")
        with st.spinner("코드를 실행하는 중이에요... (최대 5초)"):
            st.session_state["run_result"] = code_runner.run_code(code)
        st.session_state["feedback"] = None  # 코드가 바뀌었을 수 있으니 이전 채점은 지웁니다
        if grade_clicked:  # 채점 버튼이었다면 AI에게 채점도 받습니다
            st.session_state["feedback"] = grade(problem, code, st.session_state["run_result"])

    if st.session_state["run_result"]:  # 마지막 실행 결과가 있으면 보여줍니다
        code_runner.show_run_result(st.session_state["run_result"], problem["example_output"])
    if st.session_state["feedback"]:  # 채점 결과가 있으면 보여줍니다
        st.subheader("📝 채점 결과")
        st.markdown(st.session_state["feedback"])

    # ----- 4. 정답 코드 (스스로 풀어 본 다음에!) -----
    with st.expander("🔑 정답 코드 보기 (먼저 스스로 풀어 보세요!)"):
        st.code(problem["solution"], language="python")
