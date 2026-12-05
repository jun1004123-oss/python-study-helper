# basic_tab.py - 연습문제 페이지의 "📘 기초 문제집" 탭을 그리는 모듈입니다.
# 문제는 exercises.py 에 미리 적어 두었고, 채점은 AI 없이 "출력 비교"로 합니다. (API 키 없이도, 무료로 써요)
# 푼 문제 목록은 progress.json 파일에 저장해서, 앱을 껐다 켜도 진도가 남아 있어요.

import json  # 파이썬 리스트/딕셔너리를 파일에 저장하고 다시 읽는 도구
import os  # 파일 경로를 다루는 도구

import streamlit as st  # 웹 화면을 만드는 도구

import ai_helper  # AI에게 물어보는 도우미 모듈 (피드백 받을 때만 씀)
import code_runner  # 내 코드를 실행하는 도우미 모듈
import exercises  # 기초 문제들이 들어 있는 모듈

# progress.json 은 이 파일(basic_tab.py)과 같은 폴더(프로젝트 폴더)에 만들어요.
# __file__ 은 "지금 이 파일의 위치"예요. 앱을 어느 폴더에서 실행해도 같은 곳에 저장돼요.
PROGRESS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress.json")


# ----- 1. 진도 저장하고 불러오기 -----


def load_progress():
    """progress.json 에서 푼 문제의 id 리스트를 읽어 옵니다. 파일이 없거나 깨졌으면 빈 리스트."""
    try:
        with open(PROGRESS_PATH, encoding="utf-8") as file:
            data = json.load(file)  # 파일 내용(JSON) → 딕셔너리
        return list(data["solved"])  # {"solved": ["var-1", ...]} 에서 리스트만 꺼냅니다
    except (OSError, json.JSONDecodeError, KeyError, TypeError):  # 파일 없음, 모양이 깨짐 등
        return []  # 처음부터 시작


def save_progress(solved_ids):
    """푼 문제의 id 리스트를 progress.json 에 저장합니다."""
    try:
        with open(PROGRESS_PATH, "w", encoding="utf-8") as file:
            json.dump({"solved": sorted(solved_ids)}, file, ensure_ascii=False, indent=2)
    except OSError:  # 저장하지 못했으면 (폴더 권한 문제 등) 앱은 그대로 쓰고 안내만 합니다
        st.warning("진도를 파일에 저장하지 못했어요. 앱을 끄면 이번 진도는 사라질 수 있어요.")


# ----- 2. 채점하기 (출력 비교) -----


def normalize_output(text):
    """비교하기 전에 줄 끝 공백과 맨 끝 빈 줄을 지워서, 눈에 안 보이는 차이로 틀리지 않게 합니다."""
    lines = []
    for line in text.split("\n"):  # 한 줄씩 보면서
        lines.append(line.rstrip())  # 줄 끝의 공백을 지웁니다
    while len(lines) > 0 and lines[-1] == "":  # 맨 끝 줄이 비어 있으면
        lines.pop()  # 지웁니다
    return "\n".join(lines)  # 다시 한 덩어리 글자로 합칩니다


def is_correct(result, expected_output):
    """실행 결과(result)가 정답이면 True. 아래 세 가지를 모두 만족해야 해요.
    1. 시간 초과로 멈추지 않았고, 2. 출력이 너무 많아서 멈추지 않았고, 3. 에러로 멈추지 않았고
    4. 출력이 기대 출력과 같아야 해요.
    에러로 멈춘 코드는 출력이 맞아도 정답이 아니에요. (경고 메시지는 에러가 아니라서 괜찮아요)
    """
    if result["timed_out"]:  # 끝나지 않은 코드는 정답이 아니에요
        return False
    if result["too_much_output"]:  # 출력이 너무 많아서 멈춘 코드도 정답이 아니에요
        return False
    if "Traceback (most recent call last)" in result["error"]:  # 에러(예외)로 멈춘 코드는 정답이 아니에요
        return False
    return normalize_output(result["output"]) == normalize_output(expected_output)


# ----- 3. 문제 찾기 -----


def find_problem(problem_id):
    """id 로 문제 딕셔너리를 찾아 돌려줍니다. 없으면 None."""
    for problem in exercises.BASIC_PROBLEMS:
        if problem["id"] == problem_id:
            return problem
    return None


def problems_in_topic(topic):
    """이 주제에 속한 문제들의 id 리스트를 돌려줍니다."""
    ids = []
    for problem in exercises.BASIC_PROBLEMS:
        if problem["topic"] == topic:
            ids.append(problem["id"])
    return ids


def next_unsolved_id(current_id):
    """지금 문제 다음에 오는, 아직 안 푼 문제의 id 를 돌려줍니다. 다 풀었으면 None."""
    all_ids = []
    for problem in exercises.BASIC_PROBLEMS:
        all_ids.append(problem["id"])
    start = all_ids.index(current_id)  # 지금 문제가 몇 번째인지
    for step in range(1, len(all_ids) + 1):  # 바로 다음 문제부터 한 바퀴 돌면서
        candidate = all_ids[(start + step) % len(all_ids)]  # % 로 끝까지 가면 처음으로 돌아가요
        if candidate not in st.session_state["basic_solved"]:  # 안 푼 문제를 찾으면
            return candidate
    return None


# ----- 4. 버튼과 입력칸이 바뀔 때 부르는 함수들 (on_change, on_click) -----
# 선택 상자와 입력칸의 값은 다른 페이지에 다녀오면 처음 값으로 돌아가 버려요.
# 그래서 "지금 문제 id"와 "문제별 코드"를 따로 저장해 두고, 화면을 그릴 때마다 다시 넣어 줍니다.
# (AI 문제 탭의 saved_code 와 같은 방법이에요)


def go_to_problem(problem_id):
    """지금 보고 있는 문제를 바꿉니다."""
    st.session_state["basic_current_id"] = problem_id


def change_topic():
    """주제를 바꾸면 그 주제의 첫 번째 문제로 이동합니다."""
    topic = st.session_state["basic_topic"]
    go_to_problem(problems_in_topic(topic)[0])


def change_problem():
    """문제 선택 상자에서 고른 문제로 이동합니다."""
    go_to_problem(st.session_state["basic_problem_select"])


def save_basic_code(problem_id):
    """입력칸의 코드를 문제별 저장 상자(basic_codes)에 복사해 둡니다."""
    st.session_state["basic_codes"][problem_id] = st.session_state["basic_user_code"]


def save_basic_input(problem_id):
    """'입력값' 칸의 글자를 문제별 저장 상자(basic_inputs)에 복사해 둡니다."""
    st.session_state["basic_inputs"][problem_id] = st.session_state["basic_user_input"]


def reset_progress():
    """진도를 모두 지우고 저장합니다. (내가 쓴 코드는 그대로 둬요)"""
    st.session_state["basic_solved"].clear()  # 리스트를 비우고
    save_progress(st.session_state["basic_solved"])  # 빈 진도를 저장합니다
    st.session_state["basic_reset_sure"] = False  # 확인 체크도 다시 꺼 둡니다
    st.session_state["basic_reset_done"] = True  # 다시 그릴 때 안내하려고 표시


# ----- 5. AI 피드백 (틀렸을 때만, 정답은 알려주지 않게) -----


def ask_feedback(problem, code, result):
    """틀린 코드에 대한 AI 피드백 글을 받아 옵니다. 실패하면 None."""
    stdin_text = problem.get("stdin", "")  # 채점에 쓴 입력값 (없으면 빈 글자)
    prompt = f"""초보자가 아래 연습문제를 풀었는데 출력이 정답과 달라요. 도와주세요.

[문제] {problem["title"]}
{problem["description"]}

[채점할 때 input()에 준 값 (한 줄에 하나씩)]
{stdin_text or "(없음)"}
(채점할 때는 input()의 안내 문구와 입력값은 출력에 넣지 않고, print로 출력한 내용만 비교해요.)

[기대 출력]
{problem["expected_output"]}

[학생의 코드]
{code}

[실제 실행 결과]
- 출력: {result["output"] or "(출력 없음)"}
- 에러: {result["error"] or "(에러 없음)"}

"무엇이 다른지", "왜 그런지", "고쳐 볼 방향" 제목을 붙여 차례대로 짧게 설명해 주세요.
중요: 정답 코드 전체는 절대 보여주지 마세요. 꼭 필요하면 한두 줄 조각까지만 보여 주세요."""
    with st.spinner("AI가 내 코드를 살펴보는 중이에요..."):
        return ai_helper.ask_ai(prompt)  # 피드백 글 (실패하면 None)


# ----- 6. 탭 화면 그리기 -----


def show_basic_tab():
    """기초 문제집 탭 전체를 그립니다."""
    problems = exercises.BASIC_PROBLEMS  # 모든 기초 문제가 담긴 리스트

    # 기억 상자(session_state)에 기본값 넣기 (처음 한 번만)
    if "basic_solved" not in st.session_state:
        st.session_state["basic_solved"] = load_progress()  # 파일에 저장된 진도 불러오기
    if "basic_current_id" not in st.session_state:
        st.session_state["basic_current_id"] = problems[0]["id"]  # 첫 문제부터
    if "basic_codes" not in st.session_state:
        st.session_state["basic_codes"] = {}  # {문제 id: 내 코드}
    if "basic_inputs" not in st.session_state:
        st.session_state["basic_inputs"] = {}  # {문제 id: '입력값' 칸의 글자}
    if "basic_result" not in st.session_state:
        st.session_state["basic_result"] = None  # 마지막 실행/채점 결과
    if "basic_feedback" not in st.session_state:
        st.session_state["basic_feedback"] = None  # 마지막 AI 피드백
    solved = st.session_state["basic_solved"]

    # ----- 진도 -----
    solved_count = 0
    for problem in problems:
        if problem["id"] in solved:
            solved_count = solved_count + 1
    st.progress(solved_count / len(problems))  # 0.0 ~ 1.0 사이의 값으로 막대를 채웁니다
    st.write(f"**{solved_count} / {len(problems)} 문제 완료**")

    # ----- 주제와 문제 고르기 -----
    problem = find_problem(st.session_state["basic_current_id"])
    if problem is None:  # 문제 목록이 바뀌어서 id 를 못 찾으면 첫 문제로
        problem = problems[0]
        st.session_state["basic_current_id"] = problem["id"]
    problem_id = problem["id"]

    # 선택 상자에 id 대신 보여줄 글자를 만드는 함수예요. 푼 문제 앞에는 ✅ 를 붙입니다.
    # (함수 안에 만든 함수라서, 바로 위에서 만든 solved 리스트를 그대로 쓸 수 있어요)
    def show_title(an_id):
        title = find_problem(an_id)["title"]
        if an_id in solved:
            return "✅ " + title
        return title

    st.session_state["basic_topic"] = problem["topic"]  # 선택 상자에 지금 주제를 넣고 그리기
    st.selectbox("주제", exercises.TOPICS, key="basic_topic", on_change=change_topic)
    st.session_state["basic_problem_select"] = problem_id  # 지금 문제를 넣고 그리기
    st.selectbox(
        "문제",
        problems_in_topic(problem["topic"]),
        key="basic_problem_select",
        format_func=show_title,  # id 대신 제목(+✅)을 보여줍니다
        on_change=change_problem,
    )
    next_id = next_unsolved_id(problem_id)
    if next_id is None:  # 모든 문제를 풀었으면
        st.success(f"🎉 {len(problems)}문제를 모두 풀었어요! 정말 대단해요.")
    else:
        st.button("다음 문제 ▶", key="basic_next", on_click=go_to_problem, args=(next_id,))

    # ----- 문제 보여주기 -----
    st.subheader(f"📌 {problem['title']}")
    st.markdown(problem["description"])
    grading_input = problem.get("stdin", "")  # 채점할 때 input()에 줄 값 (없는 문제는 빈 글자)
    if grading_input:  # input()을 쓰는 문제라면
        st.write("**채점할 때 쓰는 입력값** (input()이 위에서부터 한 줄씩 받아 가요)")
        st.code(grading_input, language=None)
        st.write("**기대 출력** (정답 코드를 실행하면 이렇게 나와요. input 안내 문구와 입력값은 빼고 print 출력만)")
    else:
        st.write("**기대 출력** (정답 코드를 실행하면 이렇게 나와요)")
    st.code(problem["expected_output"], language=None)
    with st.expander("💡 힌트 보기"):
        st.markdown(problem["hint"])

    # ----- 코드 쓰고 실행/채점하기 -----
    codes = st.session_state["basic_codes"]
    if problem_id not in codes:  # 처음 보는 문제면 시작 코드로 채워 둡니다
        codes[problem_id] = problem["starter_code"]
    st.session_state["basic_user_code"] = codes[problem_id]  # 이 문제의 코드를 입력칸에 넣기
    code = st.text_area(
        "내 코드",
        key="basic_user_code",
        height=250,
        on_change=save_basic_code,
        args=(problem_id,),  # 어느 문제의 코드인지 알려 줍니다
    )

    # '입력값' 칸: input()에 줄 값을 한 줄에 하나씩 적어요. 처음에는 문제에 정해진 값으로 채워 둡니다.
    inputs = st.session_state["basic_inputs"]
    if problem_id not in inputs:
        inputs[problem_id] = grading_input
    st.session_state["basic_user_input"] = inputs[problem_id]  # 이 문제의 입력값을 칸에 넣기
    user_input = st.text_area(
        "⌨️ 입력값 (한 줄에 하나씩)",
        key="basic_user_input",
        height=80,
        on_change=save_basic_input,
        args=(problem_id,),
    )
    st.caption(
        "input()을 부를 때마다 이 칸의 값을 위에서부터 한 줄씩 차례로 받아 가요. "
        "'실행해 보기'는 이 칸의 값을 쓰고, '채점하기'는 문제에 정해진 입력값으로 해요."
    )

    left, right = st.columns(2)
    run_clicked = left.button("▶️ 실행해 보기", key="basic_run")
    grade_clicked = right.button("✅ 채점하기", key="basic_grade", type="primary")

    if run_clicked or grade_clicked:  # 둘 중 하나를 눌렀으면 코드를 실행합니다
        with st.spinner("코드를 실행하는 중이에요... (최대 5초)"):
            if grade_clicked:
                # 채점: 문제에 정해진 입력값으로, input()의 안내 문구와 입력값은 출력하지 않고 실행해요
                result = code_runner.run_code(code, stdin_text=grading_input, show_input=False)
            else:
                # 실행해 보기: 내가 적은 입력값으로, 터미널처럼 안내 문구와 입력값도 보여주며 실행해요
                result = code_runner.run_code(code, stdin_text=user_input, show_input=True)
        correct = is_correct(result, problem["expected_output"])
        st.session_state["basic_result"] = {
            "problem_id": problem_id,  # 어느 문제의 결과인지
            "graded": grade_clicked,  # 채점이었는지 (False 면 그냥 실행)
            "correct": correct,
            "run": result,
        }
        st.session_state["basic_feedback"] = None  # 코드가 바뀌었을 수 있으니 이전 피드백은 지웁니다
        if grade_clicked and correct:
            if problem_id not in solved:  # 처음 맞힌 문제면 진도에 추가하고 저장
                solved.append(problem_id)
                save_progress(solved)
            st.session_state["basic_celebrate"] = True  # 다시 그린 뒤에 풍선을 띄우려고 표시
            st.rerun()  # 진도 막대와 ✅ 표시가 바로 바뀌도록 화면을 처음부터 다시 그립니다

    # 마지막 결과가 "지금 문제"의 것일 때만 보여줍니다
    last = st.session_state["basic_result"]
    if last is not None and last["problem_id"] == problem_id:
        result = last["run"]
        if not last["graded"]:  # 그냥 실행이었으면
            code_runner.show_run_result(result, problem["expected_output"], uses_input="input(" in code)
        elif last["correct"]:  # 채점했는데 정답이면
            st.success("✅ 정답이에요! 잘했어요.")
            if st.session_state.pop("basic_celebrate", False):  # 방금 맞혔으면
                st.balloons()  # 축하 풍선!
            if result["error"]:  # 출력은 맞고 에러로 멈춘 게 아닌 경고 메시지만 있었다면 알려줍니다
                st.warning("출력은 맞았지만 아래 경고 메시지도 나왔어요.")
                st.code(result["error"], language=None)
        else:  # 채점했는데 틀렸으면
            st.error("❌ 아직 정답이 아니에요. 내 출력과 기대 출력을 비교해 보세요.")
            if grading_input:  # input()을 쓰는 문제라면 채점 방식도 알려줍니다
                st.caption("채점은 문제에 정해진 입력값으로 실행하고, input 안내 문구와 입력값은 빼고 비교했어요.")
            mine, expected = st.columns(2)  # 나란히 두 칸
            mine.write("**내 출력**")
            mine.code(result["output"] or "(출력 없음)", language=None)
            expected.write("**기대 출력**")
            expected.code(problem["expected_output"], language=None)
            if result["error"]:  # 에러가 났다면 에러도 보여줍니다
                st.error("에러가 났어요. 아래 메시지를 읽어 보세요.")
                st.code(result["error"], language=None)

            # 틀렸을 때만 AI 피드백 버튼을 보여줍니다 (이 버튼만 API 키가 필요해요)
            if st.button("🤖 AI에게 피드백 받기", key="basic_ai_feedback"):
                if not ai_helper.has_api_key():  # 키가 없으면 안내만 (페이지는 멈추지 않아요)
                    ai_helper.show_key_message()
                else:
                    text = ask_feedback(problem, code, result)
                    if text:  # 피드백을 잘 받았으면 저장
                        st.session_state["basic_feedback"] = {"problem_id": problem_id, "text": text}

    feedback = st.session_state["basic_feedback"]
    if feedback is not None and feedback["problem_id"] == problem_id:
        st.subheader("🤖 AI 피드백")
        st.markdown(feedback["text"])

    # ----- 해설 (푼 다음에만) -----
    if problem_id in solved:
        st.subheader("📖 해설")
        st.markdown(problem["explanation"])

    # ----- 정답 코드 (확인 체크를 해야 보여요) -----
    with st.expander("🔑 정답 코드 보기"):
        if st.checkbox("먼저 스스로 풀어 봤어요. 정답을 볼게요.", key=f"basic_show_solution_{problem_id}"):
            st.code(problem["solution"], language="python")

    # ----- 진도 초기화 -----
    with st.expander("🔄 진도 초기화"):
        sure = st.checkbox("정말 모든 진도를 지울게요.", key="basic_reset_sure")
        # on_click: 버튼을 누르면 화면을 다시 그리기 "전에" reset_progress 가 먼저 실행돼요
        st.button("진도 초기화", key="basic_reset", disabled=not sure, on_click=reset_progress)
        if st.session_state.pop("basic_reset_done", False):  # 방금 초기화했으면 안내
            st.success("진도를 초기화했어요. (내가 쓴 코드는 그대로 남아 있어요)")
