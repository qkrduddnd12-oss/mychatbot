
import os
import streamlit as st
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

# 1. Streamlit 페이지 설정
st.set_page_config(page_title="과일 전문가 AI", page_icon="🍓", layout="wide")
st.title("🍓 과일 전문가 AI 챗봇")
st.caption("과일에 대해 무엇이든 물어보세요! 좌측 메뉴에서 AI의 성격을 조절할 수 있어요.")

# 2. 사이드바(Sidebar)에 매개변수 조절 위젯 추가
with st.sidebar:
    st.header("⚙️ 챗봇 상세 설정")
    st.write("마우스로 슬라이더를 움직여 값을 조절해 보세요!")

    # 각 슬라이더 위젯 (라벨, 최소값, 최대값, 기본값, 조절단위)
    message_cnt = st.slider("🧠 기억할 이전 대화 수", min_value=1, max_value=10, value=3)
    max_tokens = st.slider("📝 최대 답변 길이 (Max Tokens)", min_value=100, max_value=2000, value=644)
    temperature = st.slider("🎨 창의성 (Temperature)", min_value=0.0, max_value=2.0, value=0.7, step=0.1)
    top_p = st.slider("🎯 핵심 샘플링 (Top P)", min_value=0.0, max_value=1.0, value=0.95, step=0.05)
    frequency_penalty = st.slider("🔁 단어 반복 제어 (Frequency)", min_value=-2.0, max_value=2.0, value=0.0, step=0.1)
    presence_penalty = st.slider("🔄 화제 전환 유도 (Presence)", min_value=-2.0, max_value=2.0, value=0.0, step=0.1)

    message_limit = message_cnt * 2

# 3. Azure OpenAI 클라이언트 초기화 (secrets 파일 연동)
if "client" not in st.session_state:
    st.session_state.client = AzureOpenAI(
        azure_endpoint=st.secrets["AZURE_OAI_ENDPOINT"],
        api_key=st.secrets["AZURE_OAI_KEY"],
        api_version="2025-01-01-preview",
    )

# 4. 세션 상태에 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": "너는 과일전문가야. 사용자가 과일에 대해서 질문하면 맛과 영양성분 등에 대해서 귀여운 어투로 대답해줘. 답변의 길이는 200자 이내로"
                }
            ]
        }
    ]

# 5. 기존 대화 내역 화면에 출력 (시스템 프롬프트 제외)
for msg in st.session_state.messages:
    if msg["role"] != "system":
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"][0]["text"])

# 6. 사용자 입력 및 AI 응답 처리
if user_input := st.chat_input("예: 딸기의 비타민 함량은 얼마나 돼?"):

    # 사용자 질문 출력 및 저장
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": [{"type": "text", "text": user_input}]
    })

    # 메모리 관리: 설정한 대화 수(message_limit)를 넘어가면 오래된 대화 삭제
    if len(st.session_state.messages) > (1 + message_limit):
        st.session_state.messages = [st.session_state.messages[0]] + st.session_state.messages[-message_limit:]

    # AI 응답 생성
    with st.chat_message("assistant"):
        with st.spinner("과일 전문가가 답변을 생각 중이에요... 🍎"):
            completion = st.session_state.client.chat.completions.create(
                model=st.secrets["AZURE_OAI_DEPLOYMENT"],
                messages=st.session_state.messages,
                max_tokens=max_tokens,             # 사이드바에서 설정한 값 적용
                temperature=temperature,           # 사이드바에서 설정한 값 적용
                top_p=top_p,                       # 사이드바에서 설정한 값 적용
                frequency_penalty=frequency_penalty, # 사이드바에서 설정한 값 적용
                presence_penalty=presence_penalty,   # 사이드바에서 설정한 값 적용
                stream=False
            )

            ai_response = completion.choices[0].message.content
            st.markdown(ai_response)

    # AI 답변 저장
    st.session_state.messages.append({
        "role": "assistant",
        "content": [{"type": "text", "text": ai_response}]
    })
