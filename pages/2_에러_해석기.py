# 2단계: ai_helper.py 의 함수들을 가져다 써서 훨씬 짧아진 페이지입니다.
# 1번 페이지의 코드와 비교해 보세요.

import streamlit as st  # 웹 화면을 만드는 도구

import ai_helper  # 우리가 만든 도우미 모듈 (ai_helper.py)

st.set_page_config(page_title="에러 해석기", page_icon="🛠️")  # 탭 제목과 아이콘
st.title("🛠️ 에러 해석기")  # 큰 제목
st.write("에러가 났다면 코드와 에러 메시지를 붙여넣어 보세요. 원인과 고치는 법을 알려줘요.")

if not ai_helper.has_api_key():  # 키가 없으면
    ai_helper.show_key_help()  # 안내를 보여주고 멈춥니다

code = st.text_area("내 코드", height=200)  # 코드 입력칸
error_message = st.text_area("에러 메시지 (권장)", height=150)  # 에러 메시지 입력칸

if st.button("원인 찾기"):  # 버튼을 눌렀을 때
    if code.strip() == "":  # 코드가 비어 있으면
        st.warning("내 코드를 입력해 주세요.")
    else:
        if error_message.strip() == "":  # 에러 메시지가 비어 있으면
            st.info("에러 메시지가 없어서, 코드에서 문제가 될 만한 부분을 찾아볼게요.")
            error_part = "(에러 메시지 없음. 코드에서 생길 만한 문제를 찾아 주세요.)"
        else:
            error_part = error_message

        # f-string: 문자열 앞에 f를 붙이면 {변수} 자리에 변수의 값이 들어갑니다
        prompt = f"""파이썬 초보자가 에러를 만났어요. 아래 내용을 보고 알려 주세요.

[내 코드]
{code}

[에러 메시지]
{error_part}

다음 4가지를 제목을 붙여 순서대로 설명해 주세요.
1. 에러 이름의 뜻
2. 왜 에러가 났는지
3. 고치는 방법 (고친 코드 포함)
4. 다음에 같은 실수를 피하는 팁"""

        with st.spinner("원인을 찾는 중이에요..."):  # 기다리는 동안 표시
            answer = ai_helper.ask_ai(prompt)  # 도우미 함수로 Claude에게 물어봅니다
        if answer:  # 성공해서 답이 있을 때만 (실패하면 None)
            st.markdown(answer)  # 결과 보여주기
