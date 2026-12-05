# ai_helper.py - 3단계: 함수와 모듈 배우기
# 1번 페이지(코드 설명기)에서 반복되던 "키 확인 + Claude 호출" 코드를 함수로 묶어 둔 파일입니다.
# 다른 파일에서 `import ai_helper` 로 불러와 `ai_helper.ask_ai(...)` 처럼 쓸 수 있어요.

import json  # JSON 글자를 파이썬 딕셔너리로 바꾸는 도구
import os  # 환경 변수(컴퓨터에 저장된 설정값)를 읽기 위한 도구

import anthropic  # Claude를 부르기 위한 공식 도구
import streamlit as st  # 화면에 에러 메시지를 보여주기 위한 도구
from dotenv import load_dotenv  # .env 파일의 내용을 환경 변수로 불러오는 도구

# 사용할 Claude 모델 이름입니다. 빠르고 저렴한 모델이에요.
# 더 좋은 답이 필요하면 "claude-sonnet-5-5"로 바꾸세요.
MODEL = "claude-haiku-5-5"

# Claude에게 "너는 이런 역할이야"라고 알려주는 기본 지시문입니다.
SYSTEM_PROMPT = (
    "너는 파이썬을 처음 배우는 완전 초보자를 가르치는 친절한 한국어 선생님이야. "
    "어려운 용어는 쉬운 말로 풀어서 설명하고, 짧은 예시 코드를 함께 보여줘. "
    "존댓말을 쓰고, 초보자가 주눅 들지 않게 격려해 줘."
)

# .env 파일에 처음 들어 있는 가짜 값(자리 표시자)입니다.
PLACEHOLDER = "여기에_키_입력"


def has_api_key():
    """API 키가 제대로 설정되어 있으면 True, 아니면 False를 돌려줍니다."""
    load_dotenv()  # .env 파일이 있으면 그 안의 값을 읽어 옵니다
    key = os.environ.get("ANTHROPIC_API_KEY")  # 환경 변수에서 키를 꺼냅니다 (없으면 None)
    if key is None or key.strip() == "":  # 키가 아예 없거나 비어 있으면
        return False
    if key.strip() == PLACEHOLDER:  # 가짜 값 그대로이면
        return False
    return True  # 여기까지 왔다면 키가 있는 것입니다


def show_key_message():
    """키가 없을 때 설정 방법만 보여줍니다. (페이지는 멈추지 않아요)"""
    st.error(
        "API 키가 설정되지 않았어요.\n\n"
        "1. 프로젝트 폴더에서 `.env.example` 파일을 복사해 `.env` 파일을 만드세요.\n"
        "2. `.env` 파일을 열어 `여기에_키_입력` 부분을 내 API 키로 바꾸세요.\n"
        "3. 파일을 저장한 뒤 앱을 다시 실행하세요."
    )


def show_key_help():
    """키가 없을 때 설정 방법을 보여주고, 페이지 실행을 멈춥니다."""
    show_key_message()  # 안내를 보여주고
    st.stop()  # 이 아래 코드는 실행하지 않고 페이지를 멈춥니다


def get_client():
    """Claude와 대화할 때 쓰는 '클라이언트'를 만들어 돌려줍니다."""
    load_dotenv()  # 키를 불러오고
    return anthropic.Anthropic()  # 환경 변수의 키를 자동으로 사용합니다


def show_api_error(error):
    """에러 종류에 맞는 쉬운 한국어 안내를 화면에 보여줍니다."""
    if isinstance(error, anthropic.AuthenticationError):  # 키가 틀린 경우
        st.error("API 키가 올바르지 않아요. .env 파일의 키를 다시 확인해 주세요.")
    elif isinstance(error, anthropic.APIConnectionError):  # 인터넷 문제
        st.error("Claude에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
    elif isinstance(error, anthropic.RateLimitError):  # 너무 많이 요청한 경우
        st.error("요청이 너무 많아요. 잠시 후에 다시 시도해 주세요.")
    else:  # 그 밖의 모든 API 에러
        st.error(f"Claude 호출 중 문제가 생겼어요: {error}")


# 에러 처리 방식 (초보자용 설명):
# 함수 안에서 에러를 잡아(try/except) 화면에 안내를 보여주고 None을 돌려줍니다.
# 그래서 사용하는 쪽에서는 `if answer:` 로 성공했는지만 확인하면 됩니다.
def ask_ai(prompt, max_tokens=1500):
    """질문(prompt)을 보내고 Claude의 답변 글자(str)를 돌려줍니다. 실패하면 None."""
    try:
        client = get_client()  # 클라이언트를 만들고
        response = client.messages.create(
            model=MODEL,  # 어떤 모델을 쓸지
            max_tokens=max_tokens,  # 답변의 최대 길이
            system=SYSTEM_PROMPT,  # Claude의 역할 지시
            output_config={"effort": "low"},  # 생각을 짧게 해서 빠르게 답하게 함
            messages=[{"role": "user", "content": prompt}],  # 사용자의 질문
        )
    except anthropic.APIError as error:  # Claude 관련 에러를 모두 잡습니다
        show_api_error(error)
        return None  # 실패했다는 표시
    answer = ""  # 답변 글자를 모을 빈 문자열
    for block in response.content:  # 답변은 여러 조각(block)일 수 있어요
        if block.type == "text":  # 글자 조각만 골라서
            answer = answer + block.text  # 이어 붙입니다
    return answer


def stream_ai(messages, max_tokens=1500):
    """대화 기록(messages)을 보내고 답변을 조금씩 yield 합니다. st.write_stream용.

    messages 예시: [{"role": "user", "content": "안녕"}, {"role": "assistant", "content": "안녕하세요"}, ...]
    """
    try:
        client = get_client()  # 클라이언트 만들기
        with client.messages.stream(
            model=MODEL,  # 모델
            max_tokens=max_tokens,  # 최대 길이
            system=SYSTEM_PROMPT,  # 역할 지시
            output_config={"effort": "low"},  # 빠른 답변
            messages=messages,  # 지금까지의 대화 기록
        ) as stream:
            for text_piece in stream.text_stream:  # 글자가 만들어지는 대로
                yield text_piece  # 하나씩 바깥으로 내보냅니다
    except anthropic.APIError as error:  # 에러가 나면
        show_api_error(error)  # 안내를 보여주고 끝냅니다


# ----- 5단계에서 추가: JSON(정해진 형식의 데이터)으로 답 받기 -----


def parse_json_text(text):
    """AI가 준 글자(text)에서 JSON을 찾아 딕셔너리로 바꿔 줍니다. 실패하면 None.

    AI가 가끔 ```json ... ``` 상자로 감싸거나 앞뒤에 설명을 붙일 때가 있어서,
    맨 처음 '{' 부터 맨 마지막 '}' 까지만 잘라내서 읽습니다.
    """
    start = text.find("{")  # 처음 나오는 { 의 위치 (없으면 -1)
    end = text.rfind("}")  # 마지막에 나오는 } 의 위치 (없으면 -1)
    if start == -1 or end == -1 or end < start:  # 중괄호를 못 찾으면
        return None
    json_part = text[start : end + 1]  # { 부터 } 까지만 잘라냅니다
    try:
        data = json.loads(json_part)  # JSON 글자 → 파이썬 딕셔너리
    except json.JSONDecodeError:  # JSON 모양이 깨져 있으면
        return None
    if not isinstance(data, dict):  # 딕셔너리가 아니면 (예: 리스트)
        return None
    return data


def ask_ai_json(prompt, schema, max_tokens=4000):
    """질문을 보내고 schema(설계도) 모양의 JSON 답을 딕셔너리로 돌려줍니다. 실패하면 None.

    output_config 의 "format" 에 설계도를 넣으면, Claude가 그 모양에 맞는 JSON으로만 답해요.
    (이것을 '구조화된 출력'이라고 불러요.)
    """
    try:
        client = get_client()  # 클라이언트 만들기
        response = client.messages.create(
            model=MODEL,  # 모델
            max_tokens=max_tokens,  # 최대 길이 (JSON이 중간에 잘리지 않게 넉넉히)
            system=SYSTEM_PROMPT,  # 역할 지시
            output_config={
                "effort": "low",  # 빠른 답변
                "format": {"type": "json_schema", "schema": schema},  # 이 모양의 JSON으로만 답하기
            },
            messages=[{"role": "user", "content": prompt}],  # 질문
        )
    except anthropic.APIError as error:  # Claude 관련 에러가 나면
        show_api_error(error)
        return None
    if response.stop_reason == "refusal":  # Claude가 답하기를 거절했다면
        st.error("AI가 이 요청에는 답할 수 없대요. 다른 주제로 다시 시도해 보세요.")
        return None
    text = ""  # 답변 글자를 모을 빈 문자열
    for block in response.content:  # 답변 조각들 중에서
        if block.type == "text":  # 글자 조각만
            text = text + block.text  # 이어 붙입니다
    data = parse_json_text(text)  # 글자를 딕셔너리로 바꿔 봅니다
    if data is None:  # 바꾸지 못했다면 (답이 잘렸거나 모양이 이상할 때)
        st.error("AI의 답을 읽지 못했어요. 버튼을 한 번 더 눌러 주세요.")
    return data
