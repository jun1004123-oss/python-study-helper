# project_tab.py - 미니 프로젝트 페이지(pages/5_미니_프로젝트.py)의 화면과 채점 로직입니다.
# 프로젝트 내용(이야기, 목표, 정답 등)은 projects.py 에 있고, 여기서는 그걸 읽어서 그리기만 해요.
# 채점은 AI 없이 "출력 비교"로 해요. (기초 문제집의 basic_tab.is_correct 를 그대로 빌려 써요)
# 진도는 project_progress.json 에 저장해서, 앱을 껐다 켜도 남아 있어요.

import json  # 파이썬 딕셔너리를 파일에 저장하고 다시 읽는 도구
import os  # 파일 경로를 다루는 도구

import streamlit as st  # 웹 화면을 만드는 도구

import basic_tab  # 채점 함수(is_correct)를 빌려 써요
import code_runner  # 내 코드를 실행하는 도우미 모듈
import projects  # 프로젝트 내용이 들어 있는 모듈

# project_progress.json 은 이 파일과 같은 폴더(프로젝트 폴더)에 만들어요.
PROGRESS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "project_progress.json")


# ----- 1. 진도 저장하고 불러오기 -----


def load_progress():
    """진도 파일에서 (끝낸 단계 id 리스트, {단계 id: 통과한 내 코드}) 를 읽어 옵니다. 없거나 깨졌으면 빈 값."""
    try:
        with open(PROGRESS_PATH, encoding="utf-8") as file:
            data = json.load(file)  # 파일 내용(JSON) → 딕셔너리
        return list(data["done"]), dict(data["passed_codes"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):  # 파일 없음, 모양이 깨짐 등
        return [], {}  # 처음부터 시작


def save_progress():
    """지금 진도(끝낸 단계, 통과한 코드)를 파일에 저장합니다."""
    data = {"done": st.session_state["proj_done"], "passed_codes": st.session_state["proj_passed"]}
    try:
        with open(PROGRESS_PATH, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    except OSError:  # 저장하지 못해도 앱은 그대로 쓰고 안내만 합니다
        st.warning("진도를 파일에 저장하지 못했어요. 앱을 끄면 이번 진도는 사라질 수 있어요.")


# ----- 2. 찾기 도구들 -----


def find_project(project_id):
    """id 로 프로젝트를 찾아 돌려줍니다. 없으면 첫 프로젝트."""
    for project in projects.PROJECTS:
        if project["id"] == project_id:
            return project
    return projects.PROJECTS[0]


def count_done(project):
    """이 프로젝트에서 끝낸 단계가 몇 개인지 셉니다."""
    count = 0
    for step in project["steps"]:
        if step["id"] in st.session_state["proj_done"]:
            count = count + 1
    return count


def is_unlocked(project, number):
    """number 번째(0부터) 단계를 열 수 있는지. 첫 단계거나, 바로 앞 단계를 끝냈으면 True."""
    if number == 0:
        return True
    return project["steps"][number - 1]["id"] in st.session_state["proj_done"]


def first_unfinished_id(project):
    """아직 안 끝낸 첫 단계의 id. 다 끝냈으면 마지막 단계의 id."""
    for step in project["steps"]:
        if step["id"] not in st.session_state["proj_done"]:
            return step["id"]
    return project["steps"][-1]["id"]


def step_label(project, step_id):
    """단계 목록에 보여줄 글자. ✅ 끝남 / ▶ 지금 할 차례 / 🔒 잠김"""
    number = 0
    for index, step in enumerate(project["steps"]):
        if step["id"] == step_id:
            number = index
    step = project["steps"][number]
    if step_id in st.session_state["proj_done"]:
        mark = "✅"
    elif step_id == first_unfinished_id(project):
        mark = "▶"
    else:
        mark = "🔒"
    return f"{mark} {number + 1}. {step['title']}"


# ----- 3. 버튼과 입력칸이 바뀔 때 부르는 함수들 (on_change, on_click) -----
# 입력칸의 값은 다른 페이지에 다녀오면 처음 값으로 돌아가요.
# 그래서 "지금 단계"와 "단계별 코드"를 따로 저장해 두고, 화면을 그릴 때마다 다시 넣어 줍니다.


def change_project():
    """프로젝트 선택 상자에서 고른 프로젝트로 바꿉니다."""
    st.session_state["proj_project_id"] = st.session_state["proj_project_select"]


def go_to_step(step_id):
    """지금 보고 있는 단계를 바꿉니다."""
    st.session_state["proj_step_id"] = step_id


def change_step():
    """단계 목록에서 고른 단계로 이동합니다."""
    go_to_step(st.session_state["proj_step_select"])


def save_code(step_id):
    """코드 입력칸의 글자를 단계별 저장 상자(proj_codes)에 복사해 둡니다."""
    st.session_state["proj_codes"][step_id] = st.session_state["proj_code"]


def save_input(step_id):
    """'입력값' 칸의 글자를 단계별 저장 상자(proj_inputs)에 복사해 둡니다."""
    st.session_state["proj_inputs"][step_id] = st.session_state["proj_input"]


def put_code(step_id, code):
    """이 단계의 코드를 code 로 바꿉니다. (입력칸에도 바로 넣어요)"""
    st.session_state["proj_codes"][step_id] = code
    st.session_state["proj_code"] = code


def use_previous_code(step_id, previous_code):
    """'내 코드 이어서 쓰기': 앞 단계에서 통과한 내 코드로 입력칸을 바꿉니다."""
    put_code(step_id, previous_code)


def reset_to_starter(step):
    """'처음 코드로 되돌리기': 이 단계의 시작 코드로 되돌립니다."""
    put_code(step["id"], step["starter_code"])


def show_next_hint(step_id):
    """힌트를 하나 더 보여 주도록 숫자를 올립니다."""
    hints = st.session_state["proj_hints"]
    hints[step_id] = hints.get(step_id, 0) + 1


def reset_project(project):
    """이 프로젝트의 진도와 코드를 모두 지우고 처음 단계로 돌아갑니다."""
    for step in project["steps"]:
        step_id = step["id"]
        if step_id in st.session_state["proj_done"]:
            st.session_state["proj_done"].remove(step_id)
        st.session_state["proj_passed"].pop(step_id, None)  # 통과한 코드도 지워요
        st.session_state["proj_codes"].pop(step_id, None)
        st.session_state["proj_inputs"].pop(step_id, None)
        st.session_state["proj_hints"].pop(step_id, None)
    st.session_state["proj_result"] = None
    st.session_state["proj_step_id"] = project["steps"][0]["id"]
    st.session_state["proj_final_shown"] = False  # 다 끝냈을 때 풍선을 다시 보여 주려고
    save_progress()
    st.session_state["proj_reset_sure"] = False  # 확인 체크도 다시 꺼 둡니다
    st.session_state["proj_reset_done"] = True  # 다시 그릴 때 안내하려고 표시


def go_grammar(lesson_id):
    """문법 노트 페이지가 그 레슨을 열도록 정해 두고 그 페이지로 갑니다."""
    st.session_state["lesson_current_id"] = lesson_id
    st.switch_page("pages/0_문법_노트.py")


# ----- 4. 화면 그리기 -----


def show_header(project):
    """프로젝트 소개와 진행 막대를 그립니다."""
    st.markdown(project["intro"])
    total = len(project["steps"])
    done_count = count_done(project)
    st.progress(done_count / total)  # 0.0 ~ 1.0 사이의 값으로 막대를 채웁니다
    st.write(f"**{done_count} / {total} 단계 완료**")


def show_step_picker(project):
    """단계 목록(✅ ▶ 🔒)을 그립니다."""
    step_ids = []
    labels = {}  # {단계 id: 화면에 보여줄 글자}
    for step in project["steps"]:
        step_ids.append(step["id"])
        labels[step["id"]] = step_label(project, step["id"])
    st.session_state["proj_step_select"] = st.session_state["proj_step_id"]  # 지금 단계를 넣고 그리기
    st.radio("단계", step_ids, key="proj_step_select", format_func=labels.get, on_change=change_step)


def show_story_and_goal(step):
    """사장님의 이야기, 목표, 문법 보기 버튼을 그립니다."""
    st.subheader(f"{step['title']}")
    with st.chat_message("assistant", avatar="☕"):
        st.markdown("**사장님**")
        st.markdown(step["story"])
    st.markdown("#### 🎯 이번 단계의 목표")
    st.markdown(step["goal"])
    if st.button("📖 필요한 문법 보기", key="proj_grammar"):
        go_grammar(step["lesson_id"])


def show_editor(project, number, step):
    """코드 입력칸과 입력값 칸, 코드 관련 버튼들을 그리고 (코드, 입력값)을 돌려줍니다."""
    step_id = step["id"]
    codes = st.session_state["proj_codes"]
    if step_id not in codes:  # 처음 보는 단계면 시작 코드로 채워 둡니다
        codes[step_id] = step["starter_code"]
    st.session_state["proj_code"] = codes[step_id]  # 이 단계의 코드를 입력칸에 넣기
    code = st.text_area(
        "내 코드",
        key="proj_code",
        height=max(200, 28 * (len(codes[step_id].split("\n")) + 2)),
        on_change=save_code,
        args=(step_id,),
    )

    inputs = st.session_state["proj_inputs"]
    if step_id not in inputs:  # 처음에는 이 단계에 정해진 입력값으로 채워 둡니다
        inputs[step_id] = step["stdin"]
    st.session_state["proj_input"] = inputs[step_id]
    user_input = st.text_area(
        "⌨️ 입력값 (한 줄에 하나씩)",
        key="proj_input",
        height=80,
        on_change=save_input,
        args=(step_id,),
    )
    st.caption(
        "input()을 부를 때마다 이 칸의 값을 위에서부터 한 줄씩 받아 가요. "
        "'실행해 보기'는 이 칸의 값을, '채점하기'는 이 단계에 정해진 입력값을 써요."
    )

    # 코드를 바꾸는 버튼들
    left, right = st.columns(2)
    previous_code = None
    if number > 0:  # 앞 단계에서 통과한 내 코드가 있으면 가져올 수 있어요
        previous_code = st.session_state["proj_passed"].get(project["steps"][number - 1]["id"])
    if number > 0:
        left.button(
            "↩️ 내 코드 이어서 쓰기",
            key="proj_continue",
            disabled=previous_code is None,
            on_click=use_previous_code,
            args=(step_id, previous_code),
        )
        if previous_code is None:
            left.caption("앞 단계를 통과하면 내 코드를 이어서 쓸 수 있어요.")
    right.button("처음 코드로 되돌리기", key="proj_starter", on_click=reset_to_starter, args=(step,))
    return code, user_input


def show_hints(step):
    """힌트 3개를 하나씩 보여 줍니다."""
    step_id = step["id"]
    shown = st.session_state["proj_hints"].get(step_id, 0)  # 지금까지 본 힌트 수
    for number in range(shown):
        st.info(f"💡 힌트 {number + 1}: {step['hints'][number]}")
    if shown < len(step["hints"]):
        st.button(f"💡 힌트 {shown + 1} 보기", key="proj_hint_button", on_click=show_next_hint, args=(step_id,))


def show_solution(step):
    """정답 코드는 확인 체크를 해야만 보여 줍니다."""
    with st.expander("정답 코드 보기"):
        st.caption("먼저 힌트로 스스로 풀어 보세요. 그래도 막혔을 때만 봐요.")
        sure = st.checkbox("정답을 볼래요", key=f"proj_sure_{step['id']}")
        if sure:
            st.code(step["solution"], language="python")


def run_or_grade(step, code, user_input, run_clicked, grade_clicked):
    """버튼을 눌렀으면 코드를 실행하고, 결과를 session_state 에 저장합니다. 채점에 통과하면 진도도 저장해요."""
    with st.spinner("코드를 실행하는 중이에요... (최대 5초)"):
        if grade_clicked:
            # 채점: 단계에 정해진 입력값으로, input 안내 문구와 입력값은 출력하지 않고 실행해요
            result = code_runner.run_code(code, stdin_text=step["stdin"], show_input=False)
        else:
            # 실행해 보기: 내가 적은 입력값으로, 터미널처럼 안내 문구와 입력값도 보여주며 실행해요
            result = code_runner.run_code(code, stdin_text=user_input, show_input=True)
    correct = basic_tab.is_correct(result, step["expected_output"])
    st.session_state["proj_result"] = {"step_id": step["id"], "graded": grade_clicked, "correct": correct, "run": result}
    if grade_clicked and correct:
        if step["id"] not in st.session_state["proj_done"]:
            st.session_state["proj_done"].append(step["id"])
        st.session_state["proj_passed"][step["id"]] = code  # 통과한 내 코드를 저장 (다음 단계에서 이어 써요)
        save_progress()
        st.session_state["proj_celebrate"] = True  # 다시 그린 뒤에 풍선을 띄우려고 표시
        st.rerun()  # 진도 막대와 ✅ 표시가 바로 바뀌도록 처음부터 다시 그립니다


def show_result(project, number, step, code):
    """마지막 실행/채점 결과와, 통과했을 때의 정리 글과 '다음 단계' 버튼을 그립니다."""
    last = st.session_state["proj_result"]
    step_id = step["id"]
    if last is not None and last["step_id"] == step_id:  # 지금 단계의 결과일 때만
        result = last["run"]
        if not last["graded"]:  # 그냥 실행이었으면
            code_runner.show_run_result(result, step["expected_output"], uses_input="input(" in code)
        elif last["correct"]:  # 채점했는데 정답이면
            st.success("✅ 정답이에요! 이 단계를 통과했어요.")
            if st.session_state.pop("proj_celebrate", False) and count_done(project) < len(project["steps"]):
                st.balloons()  # 축하 풍선! (마지막 단계는 아래 마무리 화면에서 보여줘요)
            if result["error"]:  # 출력은 맞고 경고 메시지만 있었다면 알려줍니다
                st.warning("출력은 맞았지만 아래 경고 메시지도 나왔어요.")
                st.code(result["error"], language=None)
        else:  # 채점했는데 틀렸으면
            st.error("❌ 아직 정답이 아니에요. 내 출력과 기대 출력을 비교해 보세요.")
            if step["stdin"]:
                st.caption("채점은 이 단계에 정해진 입력값으로 실행하고, input 안내 문구와 입력값은 빼고 비교했어요.")
            mine, expected = st.columns(2)  # 나란히 두 칸
            mine.write("**내 출력**")
            mine.code(result["output"] or "(출력 없음)", language=None)
            expected.write("**기대 출력**")
            expected.code(step["expected_output"], language=None)
            if result["error"]:
                st.error("에러가 났어요. 아래 메시지를 읽어 보세요.")
                st.code(result["error"], language=None)

    if step_id in st.session_state["proj_done"]:  # 끝낸 단계면 정리 글을 보여줍니다
        st.markdown("#### 📝 이번 단계 정리")
        st.markdown(step["recap"])
        if number < len(project["steps"]) - 1:
            next_id = project["steps"][number + 1]["id"]
            st.button("다음 단계로 ▶", key="proj_next", type="primary", on_click=go_to_step, args=(next_id,))


def show_step(project, number):
    """고른 단계 하나의 화면 전체를 그립니다. 잠긴 단계면 안내만 보여줘요."""
    step = project["steps"][number]
    if not is_unlocked(project, number):
        before = project["steps"][number - 1]["title"]
        st.info(f"🔒 아직 잠겨 있어요. 먼저 앞 단계 '{before}'를 통과해 보세요!")
        return

    show_story_and_goal(step)
    st.markdown("#### ✍️ 코드 쓰기")
    code, user_input = show_editor(project, number, step)
    left, right = st.columns(2)
    run_clicked = left.button("▶ 실행해 보기", key="proj_run")
    grade_clicked = right.button("✅ 채점하기", key="proj_grade", type="primary")
    if run_clicked or grade_clicked:
        run_or_grade(step, code, user_input, run_clicked, grade_clicked)
    show_result(project, number, step, code)
    st.divider()
    show_hints(step)
    show_solution(step)


def show_finish(project):
    """모든 단계를 끝냈을 때의 축하 화면과 내 코드 내려받기 버튼을 그립니다."""
    st.divider()
    st.subheader("🎉 프로젝트 완성!")
    if not st.session_state["proj_final_shown"]:  # 풍선은 한 번만
        st.balloons()
        st.session_state["proj_final_shown"] = True
    st.success(f"축하해요! '{project['title']}'의 {len(project['steps'])}단계를 모두 만들었어요.")
    last_id = project["steps"][-1]["id"]
    final_code = st.session_state["proj_passed"].get(last_id, st.session_state["proj_codes"].get(last_id, ""))
    st.download_button("⬇️ 내 코드 내려받기 (my_kiosk.py)", data=final_code, file_name="my_kiosk.py", mime="text/x-python")
    st.caption(
        "내려받은 파일이 있는 폴더에서 터미널에 `uv run python my_kiosk.py` 를 입력하면 실행돼요. "
        "터미널에서는 input()으로 진짜 키보드 입력을 받을 수 있어요."
    )


def show_reset(project):
    """프로젝트를 처음부터 다시 하는 버튼(확인 체크 필요)을 그립니다."""
    with st.expander("프로젝트 처음부터 다시"):
        st.caption("이 프로젝트의 진도와 통과한 코드가 모두 지워져요.")
        sure = st.checkbox("정말 처음부터 다시 할래요", key="proj_reset_sure")
        st.button("프로젝트 처음부터 다시", key="proj_reset", disabled=not sure, on_click=reset_project, args=(project,))


def show_project_page():
    """미니 프로젝트 페이지 전체를 그립니다. (pages/5_미니_프로젝트.py 에서 부르는 함수)"""
    all_projects = projects.PROJECTS

    # 기억 상자(session_state)에 기본값 넣기 (처음 한 번만)
    if "proj_done" not in st.session_state:
        done, passed = load_progress()  # 파일에 저장된 진도 불러오기
        st.session_state["proj_done"] = done  # 끝낸 단계 id 리스트
        st.session_state["proj_passed"] = passed  # {단계 id: 통과한 내 코드}
    if "proj_project_id" not in st.session_state:
        st.session_state["proj_project_id"] = all_projects[0]["id"]
    if "proj_codes" not in st.session_state:
        st.session_state["proj_codes"] = {}  # {단계 id: 입력칸의 코드}
    if "proj_inputs" not in st.session_state:
        st.session_state["proj_inputs"] = {}  # {단계 id: 입력값 칸의 글자}
    if "proj_hints" not in st.session_state:
        st.session_state["proj_hints"] = {}  # {단계 id: 본 힌트 수}
    if "proj_result" not in st.session_state:
        st.session_state["proj_result"] = None  # 마지막 실행/채점 결과
    if "proj_final_shown" not in st.session_state:
        st.session_state["proj_final_shown"] = False

    # 프로젝트 고르기
    project = find_project(st.session_state["proj_project_id"])
    st.session_state["proj_project_select"] = project["id"]
    st.selectbox(
        "프로젝트",
        [p["id"] for p in all_projects],
        key="proj_project_select",
        format_func=lambda an_id: f"{find_project(an_id)['emoji']} {find_project(an_id)['title']}",
        on_change=change_project,
    )
    if st.session_state.pop("proj_reset_done", False):
        st.info("처음부터 다시 시작해요!")
    show_header(project)

    # 지금 단계 정하기 (처음이거나 다른 프로젝트의 단계면 "할 차례"인 단계로)
    step_ids = [step["id"] for step in project["steps"]]
    if st.session_state.get("proj_step_id") not in step_ids:
        st.session_state["proj_step_id"] = first_unfinished_id(project)

    show_step_picker(project)
    number = step_ids.index(st.session_state["proj_step_id"])
    show_step(project, number)
    if count_done(project) == len(project["steps"]):
        show_finish(project)
    st.divider()
    show_reset(project)
