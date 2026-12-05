# 4단계: 리스트, for 반복문, session_state, 스트리밍을 배우는 페이지입니다.
# 대화 기록을 "리스트"에 모아 두고, for 문으로 하나씩 다시 그려요.

import streamlit as st  # 웹 화면을 만드는 도구

import ai_helper  # 우리가 만든 도우미 모듈 (ai_helper.py)

st.set_page_config(page_title="AI 튜터", page_icon="🎓")  # 탭 제목과 아이콘
st.title("🎓 AI 튜터")  # 큰 제목
st.write("파이썬에 대해 궁금한 걸 편하게 물어보세요. 대화하듯 이어서 질문할 수 있어요.")

if not ai_helper.has_api_key():  # 키가 없으면
    ai_helper.show_key_help()  # 안내를 보여주고 멈춥니다

# 비용을 아끼기 위해 AI에게는 최근 메시지 20개만 보냅니다.
# AI는 매번 보낸 대화 전체를 읽고, 읽은 글자 양만큼 요금이 나와요.
# 대화가 아주 길어져도 요금이 끝없이 늘지 않도록 앞부분은 잘라서 보내는 거예요.
MAX_MESSAGES_TO_SEND = 20

# 왜 session_state가 필요할까요?
# Streamlit은 버튼을 누르거나 글을 입력할 때마다 이 파일을 맨 위부터 끝까지 다시 실행해요.
# 그래서 보통 변수에 담은 대화 기록은 매번 사라집니다.
# st.session_state는 다시 실행되어도 지워지지 않는 "기억 상자"라서 여기에 대화를 보관해요.
if "tutor_messages" not in st.session_state:  # 처음 열었을 때만
    st.session_state["tutor_messages"] = []  # 빈 리스트로 시작합니다

# 대화 기록 리스트. 각 항목은 {"role": "user" 또는 "assistant", "content": "내용"} 딕셔너리예요.
messages = st.session_state["tutor_messages"]


def get_recent_messages(all_messages, limit):
    """대화 기록에서 최근 limit개만 잘라서 돌려줍니다.

    AI에게 보내는 대화는 반드시 사용자(user)의 말로 시작해야 해서,
    잘라낸 맨 앞이 AI(assistant)의 말이면 그 하나를 더 버립니다.
    """
    recent = all_messages[-limit:]  # 리스트 뒤에서부터 limit개 (짧으면 전부)
    while len(recent) > 0 and recent[0]["role"] != "user":  # 맨 앞이 user가 아니면
        recent = recent[1:]  # 맨 앞 하나를 빼고 다시 확인합니다
    return recent


if st.button("🔄 대화 새로 시작"):  # 버튼을 누르면
    messages.clear()  # 대화 기록 리스트를 비웁니다

if len(messages) == 0:  # 아직 대화가 없으면 환영 인사와 예시 질문을 보여줍니다
    with st.chat_message("assistant"):
        st.markdown(
            "안녕하세요! 저는 파이썬 튜터예요. 무엇이든 편하게 물어보세요 😊\n\n"
            "예를 들면 이렇게 물어볼 수 있어요.\n"
            "- 변수가 뭐예요?\n"
            "- for 문과 while 문은 뭐가 달라요?\n"
            "- 리스트에 값을 추가하려면 어떻게 해요?"
        )

# 지금까지의 대화를 for 문으로 하나씩 화면에 다시 그립니다
for message in messages:
    with st.chat_message(message["role"]):  # 말한 사람에 맞는 말풍선 안에
        st.markdown(message["content"])  # 내용을 보여줍니다

question = st.chat_input("궁금한 것을 입력하세요")  # 화면 아래 입력칸

if question:  # 사용자가 질문을 입력했다면
    messages.append({"role": "user", "content": question})  # 기록에 내 질문 추가
    with st.chat_message("user"):  # 내 말풍선에
        st.markdown(question)  # 질문을 보여줍니다

    recent_messages = get_recent_messages(messages, MAX_MESSAGES_TO_SEND)  # 최근 대화만
    with st.chat_message("assistant"):  # AI 말풍선 안에
        # stream_ai는 답을 조금씩 내보내고, write_stream은 그걸 받는 대로 화면에 씁니다.
        # 다 쓰고 나면 전체 답변 글자를 돌려줘요.
        answer = st.write_stream(ai_helper.stream_ai(recent_messages))

    if answer:  # 답을 제대로 받았을 때만 (에러가 나면 빈 값이에요)
        messages.append({"role": "assistant", "content": answer})  # 기록에 추가
    else:
        messages.pop()  # 답을 못 받았으니 방금 질문도 기록에서 빼서, 다시 물어볼 수 있게 합니다
