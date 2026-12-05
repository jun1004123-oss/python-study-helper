# code_runner.py - 5단계: 내가 쓴 파이썬 코드를 "따로" 실행해 보는 도구
#
# ⚠️⚠️⚠️ 꼭 읽어 주세요 ⚠️⚠️⚠️
# 이 파일은 입력된 코드를 "내 컴퓨터에서 진짜로" 실행합니다.
# 파일을 지우는 코드든, 무엇이든 그대로 실행될 수 있어요.
# 시간 제한은 '끝나지 않는 반복'만 막아 줄 뿐, 위험한 코드를 막아 주지는 못합니다.
# 그래서 이 앱은 혼자 공부할 때 내 컴퓨터에서만 쓰고, 절대 인터넷에 공개하면 안 돼요!
#
# input()도 쓸 수 있어요. 화면의 '입력값' 칸에 한 줄에 하나씩 적은 값을 input()이 차례로 받아 가요.
# (input()을 바꿔 끼우는 일은 runner_wrapper.py 가 해요)

import os  # 환경 변수와 파일 경로를 다루는 도구
import subprocess  # 다른 프로그램(여기서는 파이썬)을 실행하는 도구
import sys  # 지금 쓰고 있는 파이썬의 위치를 알아내는 도구
import tempfile  # 잠깐 쓰고 지울 임시 폴더를 만드는 도구
import time  # 시간을 재고, 잠깐 기다리는 도구

import streamlit as st  # 실행 결과를 화면에 보여주기 위한 도구

# 출력이 너무 길면 화면이 멈출 수 있어서, 이 글자 수까지만 보여줍니다.
MAX_OUTPUT_LENGTH = 10000

# 출력 파일이 이 크기(바이트)보다 커지면 실행을 멈춥니다. (1,000,000 바이트 = 약 1MB)
# 끝없이 print 하는 코드는 5초 만에 몇 GB를 만들 수 있어서, 컴퓨터가 멈추지 않게 막아 줘요.
MAX_FILE_SIZE = 1_000_000

# input()을 처리해 주는 도우미 프로그램(runner_wrapper.py)의 위치. 이 파일과 같은 폴더에 있어요.
WRAPPER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runner_wrapper.py")


def shorten(text):
    """글자가 너무 길면 앞부분만 남기고 안내 문구를 붙여 돌려줍니다."""
    if len(text) > MAX_OUTPUT_LENGTH:  # 너무 길면
        return text[:MAX_OUTPUT_LENGTH] + "\n\n... (출력이 너무 길어서 뒷부분은 잘랐어요)"
    return text  # 길지 않으면 그대로


def read_start(file_path):
    """파일의 앞부분만 읽어서 돌려줍니다. (아주 큰 파일도 전부 읽지 않아요)"""
    with open(file_path, encoding="utf-8", errors="replace") as file:  # 읽을 수 없는 글자는 �로
        text = file.read(MAX_OUTPUT_LENGTH + 1)  # 보여줄 만큼보다 딱 한 글자만 더 읽습니다
    return shorten(text)  # 한 글자가 더 있으면 "잘랐어요" 안내가 붙어요


def add_message(error_text, message):
    """에러 글 뒤에 안내 문구를 붙입니다. 에러 글이 비어 있으면 안내 문구만 돌려줍니다."""
    if error_text:
        return error_text.rstrip() + "\n\n" + message  # rstrip(): 끝의 빈 줄은 지우고 붙여요
    return message


def run_code(code, timeout_seconds=5, stdin_text="", show_input=True):
    """파이썬 코드(code)를 따로 실행하고, 결과를 딕셔너리로 돌려줍니다.

    ⚠️ 학습용입니다. 코드는 내 컴퓨터에서 실제로 실행되니, 이 앱을 인터넷에 공개하지 마세요.

    stdin_text: input()에 건네줄 값들. 한 줄에 하나씩 적어요. (예: "철수\n15\n")
                input()을 부를 때마다 위에서부터 한 줄씩 가져가요.
    show_input: True 면 터미널처럼 input()의 안내 문구와 입력값이 출력에 보여요. (실행해 보기)
                    예) input("이름: ") 에 "철수"를 주면 출력에 "이름: 철수" 한 줄이 생겨요.
                False 면 둘 다 보이지 않고 print 로 출력한 내용만 남아요. (채점할 때 쓰는 방식)

    돌려주는 딕셔너리는 이렇게 생겼어요. 네 가지 정보를 이름표(키)를 붙여 한 상자에 담은 거예요.
        {"output": "print로 나온 글자", "error": "에러 메시지", "timed_out": 시간초과면 True,
         "too_much_output": 출력이 너무 많아서 멈췄으면 True}
    """
    result = {"output": "", "error": "", "timed_out": False, "too_much_output": False}  # 기본값: 출력 없음, 에러 없음

    # 실행할 프로그램에 넘겨줄 환경 변수를 복사합니다.
    # 단, ANTHROPIC_ 으로 시작하는 값(API 키, 토큰 등)은 모두 빼서
    # 내가 쓴 코드가 키를 몰래 읽지 못하게 합니다.
    child_env = os.environ.copy()
    for name in list(child_env):  # 환경 변수 이름을 하나씩 보면서
        if name.startswith("ANTHROPIC_"):  # ANTHROPIC_ 으로 시작하면
            del child_env[name]  # 지웁니다

    # with 블록이 끝나면 임시 폴더와 그 안의 파일이 자동으로 지워집니다.
    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, "my_code.py")  # 임시 폴더 안의 파일 경로
        with open(file_path, "w", encoding="utf-8") as file:  # 파일을 열어서
            file.write(code)  # 코드를 저장합니다

        # input()에 줄 값들도 파일로 저장해 둡니다. 실행할 때 이 파일을 "키보드 입력" 대신 연결해요.
        input_path = os.path.join(temp_dir, "input.txt")
        with open(input_path, "w", encoding="utf-8") as file:
            file.write(stdin_text)

        # 출력과 에러는 메모리가 아니라 임시 폴더 안의 파일에 모읍니다.
        # (메모리에 모으면, 끝없이 print 하는 코드 때문에 앱이 몇 GB를 쓰다 멈출 수 있어요)
        output_path = os.path.join(temp_dir, "output.txt")
        error_path = os.path.join(temp_dir, "error.txt")

        if show_input:
            input_mode = "show"  # 안내 문구와 입력값을 보여주기
        else:
            input_mode = "hide"  # 둘 다 숨기기 (채점용)

        # 실행할 명령: [파이썬 위치, 옵션들, 도우미 프로그램, 내 코드 파일 이름, 보여주기/숨기기]
        # 내 코드를 바로 실행하지 않고, runner_wrapper.py 가 input()을 바꿔 끼운 다음 내 코드를 실행해요.
        # -I       : 다른 설정의 영향을 받지 않는 '격리 모드'로 실행
        # -u       : print 결과를 모아 두지 않고 바로 내보냄
        #            (그래야 시간 초과로 멈춰도 그 전까지의 출력을 볼 수 있어요)
        # -X utf8  : 한글이 깨지지 않게 UTF-8로 입출력
        #            (-I 모드는 PYTHONIOENCODING 같은 환경 변수를 무시해서, 이 옵션으로 정해 줍니다)
        # "my_code.py" 는 임시 폴더 기준의 짧은 이름이라, 에러에 긴 폴더 경로 대신 이 이름만 나와요.
        command = [sys.executable, "-I", "-u", "-X", "utf8", WRAPPER_PATH, "my_code.py", input_mode]
        with (
            open(output_path, "w") as output_file,
            open(error_path, "w") as error_file,
            open(input_path, "rb") as input_file,
        ):
            process = subprocess.Popen(
                command,
                stdout=output_file,  # print 결과는 output.txt 로
                stderr=error_file,  # 에러 메시지는 error.txt 로
                stdin=input_file,  # 키보드 입력 대신 input.txt 를 연결 → input()이 한 줄씩 읽어요
                cwd=temp_dir,  # 임시 폴더 안에서 실행합니다
                env=child_env,  # API 키를 뺀 환경 변수
            )

        # 프로그램이 끝날 때까지 0.02초마다 지켜봅니다.
        start_time = time.time()  # 시작한 시각
        stop_reason = ""  # 강제로 멈춘 이유 (멈추지 않았으면 빈 글자)
        try:
            while process.poll() is None:  # poll()이 None이면 아직 실행 중이라는 뜻
                if time.time() - start_time > timeout_seconds:  # 시간이 다 됐으면
                    stop_reason = "시간 초과"
                    break
                file_size = os.path.getsize(output_path) + os.path.getsize(error_path)
                if file_size > MAX_FILE_SIZE:  # 출력이 너무 많으면
                    stop_reason = "출력 너무 많음"
                    break
                time.sleep(0.02)  # 잠깐 쉬었다가 다시 확인
        finally:
            # 아직 실행 중이라면 (시간 초과, 출력 너무 많음, 또는 예상치 못한 에러) 강제로 끝냅니다.
            if process.poll() is None:
                process.kill()
                process.wait()  # 완전히 끝날 때까지 기다립니다

        # 파일에서 앞부분만 읽어 옵니다. (임시 폴더가 지워지기 전에 읽어야 해요)
        result["output"] = read_start(output_path)
        result["error"] = read_start(error_path)

    if stop_reason == "시간 초과":
        result["timed_out"] = True
        result["error"] = add_message(
            result["error"],
            f"{timeout_seconds}초 안에 끝나지 않아서 실행을 멈췄어요. "
            "무한 반복(끝나지 않는 while 문 등)이 있는지 확인해 보세요.",
        )
    elif stop_reason == "출력 너무 많음":
        result["too_much_output"] = True  # 채점할 때 정답이 아니라고 알려 주려고 표시해 둡니다
        result["error"] = add_message(
            result["error"],
            "출력이 너무 많아서 실행을 멈췄어요. print가 끝없이 반복되고 있지 않은지 확인해 보세요.",
        )
    return result


# ----- 실행 결과를 화면에 보여주기 (연습문제 페이지의 두 탭이 함께 씁니다) -----


def show_run_result(result, expected_output, uses_input=False, has_grade_button=True):
    """실행 결과 딕셔너리를 화면에 보기 좋게 보여줍니다.

    uses_input: True 면 "input() 안내 문구와 입력값도 출력에 보여요"라는 설명을 함께 보여줍니다.
    has_grade_button: True 면 성공 메시지가 "채점 버튼을 눌러 확인해 보세요"를 안내합니다.
        채점 버튼이 없는 페이지(문법 노트)에서는 False 로 두어 그 안내가 나오지 않게 합니다.
    """
    st.subheader("🖥️ 실행 결과")
    if uses_input:
        st.caption(
            "실행해 보기에서는 터미널처럼 input()의 안내 문구와 내가 넣은 값도 함께 보여요. "
            "채점할 때는 이 둘을 빼고 print로 출력한 내용만 비교해요."
        )
    if result["output"]:  # 출력이 있으면
        st.code(result["output"], language=None)
        if result["output"].strip() == expected_output.strip():  # 예시 출력과 같으면
            if has_grade_button:  # 채점 버튼이 있는 페이지라면 채점을 안내합니다
                st.success("예시 출력과 똑같아요! 채점 버튼을 눌러 확인해 보세요.")
            else:  # 채점 버튼이 없는 페이지라면 간단히 알려 줍니다
                st.success("예상 출력과 똑같아요!")
    elif result["error"] == "":  # 출력도 에러도 없으면
        st.info("출력된 내용이 없어요. print()를 썼는지 확인해 보세요.")
    if result["error"]:  # 에러(또는 시간 초과)가 있으면
        st.error("문제가 생겼어요. 아래 메시지를 읽어 보세요.")
        st.code(result["error"], language=None)
