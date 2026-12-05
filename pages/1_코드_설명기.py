# 3단계에서 이 반복되는 코드를 ai_helper.py 함수로 묶습니다. 2번 페이지와 비교해 보세요.
# 1단계: 처음으로 Claude API를 직접 호출해 보는 페이지입니다.

import os  # 환경 변수를 읽는 도구

import anthropic  # Claude 공식 도구
import streamlit as st  # 웹 화면을 만드는 도구
from dotenv import load_dotenv  # .env 파일을 읽는 도구

st.set_page_config(page_title="코드 설명기", page_icon="🔍")  # 탭 제목과 아이콘
st.title("🔍 코드 설명기")  # 페이지 큰 제목
st.write("이해가 안 되는 파이썬 코드를 붙여넣으면 쉬운 말로 한 줄씩 설명해 줘요.")

load_dotenv()  # .env 파일에서 API 키를 불러옵니다
api_key = os.environ.get("ANTHROPIC_API_KEY")  # 환경 변수에서 키 꺼내기

# 키가 없거나 가짜 값이면 안내를 보여주고 멈춥니다
if not api_key or api_key == "여기에_키_입력":
    st.error(
        "API 키가 없어요. `.env.example` 파일을 복사해 `.env` 파일을 만들고, "
        "`여기에_키_입력` 자리에 내 키를 붙여넣은 뒤 앱을 다시 실행하세요."
    )
    st.stop()  # 여기서 페이지 실행을 멈춤

code = st.text_area("설명이 필요한 코드", height=250)  # 코드 입력칸

if st.button("설명해 줘"):  # 버튼이 눌렸을 때만 아래가 실행됩니다
    if code.strip() == "":  # 아무것도 입력하지 않았다면
        st.warning("먼저 코드를 입력해 주세요.")
    else:
        # Claude에게 보낼 요청 문장입니다
        prompt = (
            "아래 파이썬 코드를 초보자도 이해하도록 쉬운 한국어로 한 줄씩 설명해 주세요. "
            "마지막에는 이 코드가 무엇을 하는지 한 문장으로 요약해 주세요.\n\n" + code
        )
        try:
            with st.spinner("Claude가 읽는 중이에요..."):  # 기다리는 동안 빙글빙글 표시
                client = anthropic.Anthropic()  # Claude와 연결하는 클라이언트 만들기
                response = client.messages.create(  # Claude에게 메시지를 보냅니다
                    model="claude-haiku-5-5",  # 사용할 모델 이름
                    max_tokens=1500,  # 답변이 길어질 수 있는 최대 한계
                    system="너는 파이썬 초보자를 가르치는 친절한 한국어 선생님이야.",  # 역할 지시
                    output_config={"effort": "low"},  # 생각을 짧게 해서 빠르게 답하게 함
                    messages=[  # 대화 목록: 역할(role)과 내용(content)을 가진 딕셔너리들
                        {"role": "user", "content": prompt},
                    ],
                )
            answer = ""  # 답변 글자를 모을 빈 문자열
            for block in response.content:  # 답변 조각들을 하나씩 보면서
                if block.type == "text":  # 글자 조각이면
                    answer = answer + block.text  # 이어 붙입니다
            st.markdown(answer)  # 마크다운 형식으로 결과 보여주기
        except anthropic.AuthenticationError:  # 키가 틀린 경우
            st.error("API 키가 올바르지 않아요. .env 파일을 다시 확인해 주세요.")
        except anthropic.APIConnectionError:  # 인터넷 문제
            st.error("Claude에 연결하지 못했어요. 인터넷 연결을 확인해 주세요.")
        except anthropic.APIError as error:  # 그 밖의 Claude 에러
            st.error(f"문제가 생겼어요. 잠시 후 다시 시도해 주세요. ({error})")
