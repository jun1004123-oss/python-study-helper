# runner_wrapper.py - code_runner.py 가 내 코드를 실행할 때 "먼저" 실행하는 작은 도우미 프로그램입니다.
# 이 파일은 앱 화면에 나오지 않아요. 따로 실행된 파이썬 안에서 아래 두 가지 일을 합니다.
#
# 1. input() 바꾸기: '입력값' 칸에 적은 값을 한 줄씩 input()에게 건네줍니다.
#    - 실행해 보기(show): 터미널처럼 안내 문구와 입력한 값이 출력에 보여요.  예) 이름: 철수
#    - 채점하기(hide): 안내 문구도 입력한 값도 출력하지 않아요. print로 출력한 내용만 남아요.
# 2. 에러 메시지 깔끔하게 하기: 에러가 나면 이 파일의 줄은 빼고, "내 코드"의 줄만 보여줍니다.
#
# 사용법: python runner_wrapper.py my_code.py show   (또는 hide)

import builtins  # input, print 같은 기본 함수들이 들어 있는 상자
import sys  # 명령줄 값(sys.argv), 표준 입출력(sys.stdin, sys.stdout)을 다루는 도구
import traceback  # 에러 메시지(Traceback)를 출력하는 도구

code_file = sys.argv[1]  # 실행할 내 코드 파일 이름 (예: my_code.py)
show_input = sys.argv[2] == "show"  # "show"면 안내 문구와 입력값을 출력에 보여줍니다
input_count = 0  # input()이 몇 번 불렸는지 셉니다


def my_input(prompt=""):
    """진짜 input() 대신 쓰는 함수입니다. 입력값을 한 줄씩 읽어서 돌려줘요."""
    global input_count  # 함수 바깥의 변수 input_count 를 바꾸겠다는 뜻
    input_count = input_count + 1
    if show_input:
        sys.stdout.write(str(prompt))  # 안내 문구 출력 (예: "이름: ")
    line = sys.stdin.readline()  # '입력값' 칸에서 한 줄 읽기 (더 없으면 빈 글자 "")
    if line == "":  # 읽을 값이 더 없으면 친절한 에러를 냅니다
        if show_input and prompt:
            sys.stdout.write("\n")  # 안내 문구가 있었으면 그 뒤에서 줄을 바꿔 둡니다
        raise EOFError(
            f"입력값이 부족해요: input()이 {input_count}번째 값을 기다렸는데 '입력값' 칸에 값이 더 없어요."
        )
    line = line.rstrip("\r\n")  # 줄 끝의 줄바꿈 글자는 뺍니다 (진짜 input()도 그래요)
    if show_input:
        sys.stdout.write(line + "\n")  # 터미널에서 키보드로 친 것처럼 입력값도 보여줍니다
    return line


def remove_my_lines(tb):
    """에러 기록(tb)에서 이 파일(runner_wrapper.py)의 줄을 빼고, 내 코드의 줄만 남깁니다."""
    kept = []  # 남길 기록들
    while tb is not None:  # 기록은 사슬처럼 이어져 있어서 하나씩 따라갑니다
        if tb.tb_frame.f_code.co_filename != __file__:  # 이 파일의 줄이 아니면
            kept.append(tb)  # 남깁니다
        tb = tb.tb_next  # 다음 기록으로
    for number in range(len(kept)):  # 남긴 기록끼리 다시 사슬로 이어 줍니다
        if number + 1 < len(kept):
            kept[number].tb_next = kept[number + 1]
        else:
            kept[number].tb_next = None  # 마지막 기록
    if kept:
        return kept[0]
    return None


builtins.input = my_input  # 이제 내 코드에서 input()을 부르면 my_input()이 불려요
sys.argv = [code_file]  # 내 코드 입장에서는 그냥 my_code.py 를 실행한 것처럼 보이게 합니다

with open(code_file, encoding="utf-8") as file:
    source = file.read()  # 내 코드를 글자로 읽어 옵니다

try:
    # compile(): 글자를 실행할 수 있는 코드로 바꿔요. 파일 이름을 알려 줘서 에러에 "my_code.py, line 2"처럼 나와요.
    # exec(): 그 코드를 실행해요. __name__ 을 "__main__" 으로 줘서, 직접 실행한 것과 똑같이 동작해요.
    program = compile(source, code_file, "exec")
    exec(program, {"__name__": "__main__", "__file__": code_file})
except Exception as error:  # 내 코드에서 에러가 나면 (sys.exit() 는 에러가 아니라서 그대로 끝나요)
    problem = error
    while problem is not None:  # 에러 안에 "그 전에 난 에러"가 들어 있을 수 있어서 모두 정리합니다
        problem.__traceback__ = remove_my_lines(problem.__traceback__)
        problem = problem.__context__
    traceback.print_exception(error)  # 정리한 에러 메시지를 출력합니다 (stderr 로)
    sys.exit(1)  # 에러로 끝났다는 표시
