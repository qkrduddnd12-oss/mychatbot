
import os
import streamlit as st
from openai import AzureOpenAI
from dotenv import load_dotenv

load_dotenv()

# 1. Streamlit 페이지 설정
st.set_page_config(page_title="과일 전문가 AI", page_icon="🍓")
st.title("🍓 과일 전문가 AI 챗봇")
st.caption("과일에 대해 무엇이든 물어보세요! 귀엽고 친절하게 알려드릴게요.")

# 2. 파라미터 및 환경 변수 설정
MESSAGE_CNT = 3
MAX_TOKENS = 800
TEMPERATURE = 0.7
TOP_P = 0.95
FREQUENCY_PENALTY = 0
PRESENCE_PENALTY = 0

endpoint = os.getenv("AZURE_OAI_ENDPOINT")
deployment = os.getenv("AZURE_OAI_DEPLOYMENT")
subscription_key = os.getenv("AZURE_OAI_KEY")
message_limit = MESSAGE_CNT * 2

# 3. Azure OpenAI 클라이언트 초기화 (세션에 저장)
if "client" not in st.session_state:
    st.session_state.client = AzureOpenAI(
        azure_endpoint=endpoint,
        api_key=subscription_key,
        api_version="2025-01-01-preview",
    )

# 4. 세션 상태에 대화 기록(chat_prompt) 초기화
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
            # content 리스트 안의 첫 번째 텍스트 값을 출력
            st.markdown(msg["content"][0]["text"])

# 6. 사용자 입력 처리 (기존의 input() 역할)
if user_input := st.chat_input("예: 딸기의 비타민 함량은 얼마나 돼?"):

    # 사용자가 입력한 메시지를 화면에 표시
    with st.chat_message("user"):
        st.markdown(user_input)

    # 사용자의 입력을 세션 상태(messages)에 추가
    st.session_state.messages.append({
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": user_input
            }
        ]
    })

    # 기존 대화 내역 갯수 제어 (메모리 관리)
    if len(st.session_state.messages) > (1 + message_limit):
        st.session_state.messages = [st.session_state.messages[0]] + st.session_state.messages[-message_limit:]

    # AI 응답 생성 및 출력
    with st.chat_message("assistant"):
        with st.spinner("과일 전문가가 답변을 생각 중이에요... 🍎"):
            completion = st.session_state.client.chat.completions.create(
                model=deployment,
                messages=st.session_state.messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE,
                top_p=TOP_P,
                frequency_penalty=FREQUENCY_PENALTY,
                presence_penalty=PRESENCE_PENALTY,
                stream=False
            )

            ai_response = completion.choices[0].message.content
            st.markdown(ai_response)

    # AI의 답변을 세션 상태(messages)에 추가
    st.session_state.messages.append({
        "role": "assistant",
        "content": [
            {
                "type": "text",
                "text": ai_response
            }
        ]
    })
