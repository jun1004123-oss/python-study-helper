# 0_문법_노트.py - 파이썬 문법을 짧게 읽고, 예제를 바로 실행해 보는 페이지입니다.
# 글 내용은 lessons.py 에 들어 있어요. (AI도 API 키도 필요 없어요)

import streamlit as st  # 웹 화면을 만드는 도구

import basic_tab  # 기초 문제집의 진도/문제 찾기 도구를 빌려 써요
import code_runner  # 내 코드를 실행하는 도우미 모듈
import lessons  # 문법 설명이 들어 있는 모듈

st.set_page_config(page_title="문법 노트", page_icon="📖")  # 탭 제목과 아이콘
st.title("📖 문법 노트")
st.write("문법을 짧게 읽고, 예제 코드를 직접 고쳐서 실행해 보세요. API 키 없이도 쓸 수 있어요.")

LESSONS = lessons.LESSONS  # 레슨 10개가 담긴 리스트
IDS = [lesson["id"] for lesson in LESSONS]  # 레슨 id 목록


# ----- 1. 기억 상자와 버튼에서 부르는 함수들 -----
# 입력칸의 값은 다른 레슨/페이지에 다녀오면 사라져요. 그래서 따로 저장해 두고 그릴 때마다 다시 넣어요.


def find_lesson(lesson_id):
    """id 로 레슨을 찾아 돌려줍니다."""
    for lesson in LESSONS:
        if lesson["id"] == lesson_id:
            return lesson
    return LESSONS[0]  # 못 찾으면 첫 레슨


def go_to_lesson(lesson_id):
    """지금 보는 레슨을 바꿉니다."""
    st.session_state["lesson_current_id"] = lesson_id


def change_lesson():
    """선택 상자에서 고른 레슨으로 이동합니다."""
    go_to_lesson(st.session_state["lesson_select"])


def save_example_code(key):
    """입력칸의 코드를 lesson_codes 에 복사해 둡니다."""
    st.session_state["lesson_codes"][key] = st.session_state[key]


def reset_example_code(key, original):
    """내가 고친 코드를 버리고 원래 예제 코드로 되돌립니다."""
    st.session_state["lesson_codes"][key] = original


def first_unsolved_problem(topic):
    """이 주제에서 아직 안 푼 첫 문제의 id 를 돌려줍니다. 다 풀었으면 주제의 첫 문제."""
    if "basic_solved" in st.session_state:  # 기초 문제집을 이미 열었으면 그 진도를 써요
        solved = st.session_state["basic_solved"]
    else:
        solved = basic_tab.load_progress()  # 아니면 파일에서 읽어 와요
    ids = basic_tab.problems_in_topic(topic)
    for problem_id in ids:
        if problem_id not in solved:
            return problem_id
    return ids[0]


def go_solve(topic):
    """기초 문제집이 그 주제의 문제를 열도록 정해 두고 연습문제 페이지로 갑니다."""
    st.session_state["basic_current_id"] = first_unsolved_problem(topic)
    st.switch_page("pages/4_연습문제.py")


# ----- 2. 화면 그리기 -----


def show_picker(current_id):
    """레슨 선택 상자와 이전/다음 버튼을 그립니다."""
    number = IDS.index(current_id)  # 지금 몇 번째 레슨인지 (0부터)
    st.session_state["lesson_select"] = current_id  # 선택 상자에 지금 레슨을 넣고 그리기
    st.selectbox(
        "레슨",
        IDS,
        key="lesson_select",
        format_func=lambda an_id: f"{IDS.index(an_id) + 1}. {find_lesson(an_id)['title']}",
        on_change=change_lesson,
    )
    left, right = st.columns(2)
    if number > 0:  # 첫 레슨이 아니면 이전 버튼
        left.button("◀ 이전", key="lesson_prev", on_click=go_to_lesson, args=(IDS[number - 1],))
    if number < len(IDS) - 1:  # 마지막 레슨이 아니면 다음 버튼
        right.button("다음 ▶", key="lesson_next", on_click=go_to_lesson, args=(IDS[number + 1],))


def show_example(lesson_id, number, example):
    """예제 하나(편집 가능한 코드, 실행, 되돌리기, 예상 출력, 설명)를 그립니다."""
    key = f"lesson_code_{lesson_id}_{number}"  # 레슨+예제마다 겹치지 않는 이름
    codes = st.session_state["lesson_codes"]
    if key not in codes:  # 처음 보는 예제면 원래 코드로 채워 둡니다
        codes[key] = example["code"]
    st.session_state[key] = codes[key]  # 저장해 둔 코드를 입력칸에 넣기
    st.subheader(example["title"])
    code = st.text_area(
        "코드 (고쳐 써도 돼요)",
        key=key,
        height=max(100, 30 * (code_lines(example["code"]) + 1)),
        on_change=save_example_code,
        args=(key,),
    )
    run_col, reset_col = st.columns(2)
    run_clicked = run_col.button("▶ 실행해 보기", key=f"{key}_run")
    reset_col.button("원래 코드로 되돌리기", key=f"{key}_reset", on_click=reset_example_code, args=(key, example["code"]))
    if run_clicked:  # 실행 버튼을 눌렀으면
        with st.spinner("코드를 실행하는 중이에요... (최대 5초)"):
            result = code_runner.run_code(code)
        code_runner.show_run_result(result, example["output"])
    with st.expander("예상 출력"):
        st.code(example["output"], language=None)
    st.markdown(example["explanation"])


def code_lines(code):
    """코드가 몇 줄인지 셉니다. (입력칸 높이를 정할 때 써요)"""
    return len(code.split("\n"))


def show_lesson(lesson):
    """레슨 하나의 내용을 위에서부터 그립니다."""
    st.info(lesson["summary"])
    st.markdown(lesson["body"])
    for number, example in enumerate(lesson["examples"]):
        show_example(lesson["id"], number, example)
    st.subheader("⚠️ 자주 하는 실수")
    for mistake in lesson["mistakes"]:
        st.markdown(f"- {mistake}")
    st.subheader("✏️ 직접 해 보기")
    st.markdown(lesson["try_it"])


# ----- 3. 실행 -----

if "lesson_current_id" not in st.session_state:
    st.session_state["lesson_current_id"] = IDS[0]  # 처음엔 첫 레슨
if "lesson_codes" not in st.session_state:
    st.session_state["lesson_codes"] = {}  # {입력칸 이름: 내가 쓴 코드}

current = find_lesson(st.session_state["lesson_current_id"])
show_picker(current["id"])
show_lesson(current)
st.divider()
if st.button("📝 이 문법으로 문제 풀러 가기", type="primary", key="lesson_go_solve"):
    go_solve(current["topic"])
