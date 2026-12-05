# 5_미니_프로젝트.py - 8단계로 나눠서 "카페 키오스크" 같은 프로그램을 직접 만들어 보는 페이지입니다.
# 단계 내용은 projects.py 에, 화면과 채점 로직은 project_tab.py 에 있어요. (AI도 API 키도 필요 없어요)

import streamlit as st  # 웹 화면을 만드는 도구

import project_tab  # 미니 프로젝트 화면을 그리는 모듈

st.set_page_config(page_title="미니 프로젝트", page_icon="🏗️")  # 탭 제목과 아이콘
st.title("🏗️ 미니 프로젝트")
st.write("문법을 하나씩 배우면서, 단계마다 코드를 이어 붙여 진짜 프로그램을 완성해 봐요. API 키 없이도 쓸 수 있어요.")

project_tab.show_project_page()
