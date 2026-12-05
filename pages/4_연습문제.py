# 5단계: JSON(정해진 모양의 데이터)과 조건문(if)을 배우는 페이지입니다.
# 탭이 두 개 있어요.
# - 📘 기초 문제집: 미리 준비된 문제들을 풀고, 출력을 비교해 자동으로 채점해요. (basic_tab.py, API 키 없이도 돼요)
# - 🤖 AI 문제: AI가 문제를 JSON으로 내 주면, 내가 코드를 써서 실행해 보고 채점까지 받아요. (이 파일의 아래쪽)

import streamlit as st  # 웹 화면을 만드는 도구

import ai_helper  # AI에게 물어보는 도우미 모듈
import basic_tab  # 기초 문제집 탭을 그리는 모듈
import code_runner  # 내 코드를 실행하는 도우미 모듈

st.set_page_config(page_title="연습문제", page_icon="📝")  # 탭 제목과 아이콘
st.title("📝 연습문제")  # 큰 제목
st.write("기초 문제집을 차근차근 풀거나, AI에게 새 문제를 받아 보세요. 코드를 실행해 보고 채점도 받을 수 있어요.")
st.warning("⚠️ 이 페이지는 내가 쓴 코드를 내 컴퓨터에서 실제로 실행해요. 인터넷에 공개하지 마세요.")

TOPICS = ["변수와 자료형", "입력 받기", "조건문", "반복문", "리스트", "함수"]  # 고를 수 있는 주제
LEVELS = ["아주 쉬움", "쉬움", "보통"]  # 고를 수 있는 난이도
STARTER_CODE = "# 여기에 코드를 작성하세요\n"  # 코드 입력칸의 처음 내용

# AI에게 "이 모양의 JSON으로만 답해 줘"라고 알려주는 설계도(스키마)입니다.
PROBLEM_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},  # 문제 제목
        "description": {"type": "string"},  # 문제 설명
        "stdin": {"type": "string"},  # input()에 줄 값, 한 줄에 하나씩 (input()을 안 쓰면 빈 글자 "")
        "example_output": {"type": "string"},  # 정답 코드를 실행하면 나오는 출력
        "hint": {"type": "string"},  # 힌트
        "solution": {"type": "string"},  # 정답 코드 (예시)
    },
    # 꼭 있어야 하는 키 (구조화된 출력은 모든 키가 required 여야 해서, stdin 도 넣고 대신 ""를 허락해요)
    "required": ["title", "description", "stdin", "example_output", "hint", "solution"],
    "additionalProperties": False,  # 다른 키는 넣지 않기
}

# 다시 실행되어도 지워지지 않게 기억 상자(session_state)에 기본값을 넣어 둡니다
defaults = {
    "problem": None,
    "saved_code": STARTER_CODE,
    "saved_input": "",  # '입력값' 칸의 글자
    "run_result": None,
    "run_was_grading": False,  # 마지막 실행이 채점용이었는지
    "feedback": None,
}
for key in defaults:  # 딕셔너리의 키를 하나씩 보면서
    if key not in st.session_state:  # 아직 없을 때만
        st.session_state[key] = defaults[key]  # 기본값을 넣습니다


def make_problem(topic, level):
    """AI에게 문제를 JSON으로 받아서 딕셔너리로 돌려줍니다. 실패하면 None."""
    prompt = f"""파이썬 완전 초보자를 위한 연습문제를 하나 만들어 주세요.
- 주제: {topic}
- 난이도: {level}

규칙:
1. 결과를 print()로 화면에 출력하는 문제여야 해요.
2. input()은 써도 되고 안 써도 돼요. (주제가 "입력 받기"라면 꼭 input()을 쓰는 문제로 내 주세요.)
   - input()을 쓰면, stdin에 input()에 줄 값을 쓰이는 순서대로 한 줄에 하나씩 적어 주세요. (예: "철수\n15\n")
   - input()을 쓰지 않으면 stdin은 빈 글자 ""로 두세요.
3. 파일, 인터넷, 외부 라이브러리는 쓰지 않아요.
4. solution은 15줄 이하의 쉬운 정답 코드이고, 한국어 주석을 달아 주세요.
5. example_output에는 solution에 stdin 값을 넣어 실행했을 때 print()로 나오는 출력을 정확히 그대로 적어 주세요.
   중요: input()의 안내 문구(예: "이름: ")와 입력한 값은 example_output에 넣지 마세요. print() 출력만 적어요.
6. hint에는 정답 코드를 넣지 말고 생각할 방향만 적어 주세요.
7. 매번 다른 상황(예: 과일 가게, 성적표, 날씨 등)으로 새로운 문제를 만들어 주세요."""
    with st.spinner("AI가 문제를 만드는 중이에요..."):  # 기다리는 동안 표시
        problem = ai_helper.ask_ai_json(prompt, PROBLEM_SCHEMA)  # 딕셔너리 또는 None
    if problem is None:  # 실패했으면 (안내는 ai_helper가 이미 보여줬어요)
        return None
    if "stdin" not in problem:  # 입력값이 빠져 있으면 "입력 없음"으로 채워 둡니다
        problem["stdin"] = ""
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

[채점할 때 input()에 준 값 (한 줄에 하나씩)]
{problem.get("stdin", "") or "(없음)"}

[정답일 때 나와야 하는 출력]
{problem["example_output"]}
(input()의 안내 문구와 입력값은 출력에 넣지 않고 실행했어요. print로 출력한 내용만 비교해 주세요.)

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


def save_input():
    """'입력값' 칸의 글자가 바뀔 때마다 saved_input에 복사해 둡니다."""
    st.session_state["saved_input"] = st.session_state["user_input"]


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
            st.session_state["saved_input"] = new_problem["stdin"]  # 입력값 칸은 문제의 입력값으로 채워요
            st.session_state["run_result"] = None
            st.session_state["feedback"] = None

    problem = st.session_state["problem"]
    if problem is None:  # 아직 문제가 없으면 안내만 하고 멈춥니다
        st.info("주제와 난이도를 고르고 '문제 내줘' 버튼을 눌러 보세요.")
        st.stop()

    # ----- 2. 문제 보여주기 -----
    st.subheader(f"📌 {problem['title']}")
    st.markdown(problem["description"])
    grading_input = problem.get("stdin", "")  # 채점할 때 input()에 줄 값 (없으면 빈 글자)
    if grading_input:  # input()을 쓰는 문제라면
        st.write("**채점할 때 쓰는 입력값** (input()이 위에서부터 한 줄씩 받아 가요)")
        st.code(grading_input, language=None)
        st.write("**예시 출력** (정답 코드를 실행하면 이렇게 나와요. input 안내 문구와 입력값은 빼고 print 출력만)")
    else:
        st.write("**예시 출력** (정답 코드를 실행하면 이렇게 나와요)")
    st.code(problem["example_output"], language=None)
    with st.expander("💡 힌트 보기"):  # 눌러야 펼쳐지는 상자
        st.markdown(problem["hint"])

    # ----- 3. 코드 쓰고 실행하기 -----
    st.session_state["user_code"] = st.session_state["saved_code"]  # 저장해 둔 코드를 입력칸에 넣기
    code = st.text_area("내 코드", key="user_code", height=250, on_change=save_code)  # key로 session_state와 연결
    st.session_state["user_input"] = st.session_state["saved_input"]  # 저장해 둔 입력값을 칸에 넣기
    user_input = st.text_area("⌨️ 입력값 (한 줄에 하나씩)", key="user_input", height=80, on_change=save_input)
    st.caption(
        "input()을 부를 때마다 이 칸의 값을 위에서부터 한 줄씩 차례로 받아 가요. "
        "'실행해 보기'는 이 칸의 값을 쓰고, '채점받기'는 문제에 정해진 입력값으로 해요."
    )
    left, right = st.columns(2)  # 버튼 두 개를 나란히
    run_clicked = left.button("▶️ 실행해 보기")
    grade_clicked = right.button("✅ 채점받기")

    if run_clicked or grade_clicked:  # 둘 중 하나라도 눌렀으면 먼저 실행합니다
        with st.spinner("코드를 실행하는 중이에요... (최대 5초)"):
            if grade_clicked:
                # 채점: 문제에 정해진 입력값으로, input()의 안내 문구와 입력값은 출력하지 않고 실행해요
                result = code_runner.run_code(code, stdin_text=grading_input, show_input=False)
            else:
                # 실행해 보기: 내가 적은 입력값으로, 터미널처럼 안내 문구와 입력값도 보여주며 실행해요
                result = code_runner.run_code(code, stdin_text=user_input, show_input=True)
            st.session_state["run_result"] = result
            st.session_state["run_was_grading"] = grade_clicked  # 채점용 실행이었는지 기억해 둡니다
        st.session_state["feedback"] = None  # 코드가 바뀌었을 수 있으니 이전 채점은 지웁니다
        if grade_clicked:  # 채점 버튼이었다면 AI에게 채점도 받습니다
            st.session_state["feedback"] = grade(problem, code, st.session_state["run_result"])

    if st.session_state["run_result"]:  # 마지막 실행 결과가 있으면 보여줍니다
        # 그냥 실행했을 때만 "안내 문구와 입력값도 보여요" 설명을 붙입니다 (채점 실행에는 안 보이니까요)
        show_input_note = "input(" in code and not st.session_state["run_was_grading"]
        code_runner.show_run_result(st.session_state["run_result"], problem["example_output"], uses_input=show_input_note)
    if st.session_state["feedback"]:  # 채점 결과가 있으면 보여줍니다
        st.subheader("📝 채점 결과")
        st.markdown(st.session_state["feedback"])

    # ----- 4. 정답 코드 (스스로 풀어 본 다음에!) -----
    with st.expander("🔑 정답 코드 보기 (먼저 스스로 풀어 보세요!)"):
        st.code(problem["solution"], language="python")
