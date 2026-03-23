import streamlit as st
import requests

# 기본 설정
DEFAULT_SETTINGS = {
    "api_url": "http://172.16.40.7:11434/api/chat",
    "model": "qwen3.5:9b",
    "temperature": 0.1,
    "system_prompt": "당신은 도움이 되는 AI 어시스턴트입니다."
}

# 페이지 설정
st.set_page_config(
    page_title="Streamlit Demo",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 사이드바 메뉴
st.sidebar.title("📋 메뉴aa")

menu = st.sidebar.radio(
    "네비게이션",
    options=[
        "🏠 홈",        
        "🤖 챗봇",
        "⚙️ 설정",
        "ℹ️ 정보"
    ],
    label_visibility="collapsed"
)

# 메인 콘텐츠
st.title("Streamlit 기본 데모")

if menu == "🏠 홈":
    st.header("홈")
    st.write("Streamlit 데모 애플리케이션에 오신 것을 환영합니다!")
    st.info("좌측 사이드바의 메뉴를 선택하여 다양한 기능을 체험해보세요.")


elif menu == "🤖 챗봇":
    st.header("🤖 AI 챗봇")
    
    # 세션 상태 초기화
    if "settings" not in st.session_state:
        st.session_state.settings = DEFAULT_SETTINGS.copy()
    
    try:
        # 세션 상태에 메시지 저장
        if "messages" not in st.session_state:
            st.session_state.messages = [
                {"role": "system", "content": st.session_state.settings["system_prompt"]}
            ]
        
        # 채팅 히스토리 표시
        for message in st.session_state.messages:
            if message["role"] != "system":
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        
        # 사용자 입력
        if prompt := st.chat_input("메시지를 입력하세요..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # AI 응답 생성
            with st.chat_message("assistant"):
                with st.spinner("생각 중..."):
                    try:
                        # Ollama API 호출
                        messages_for_api = [msg for msg in st.session_state.messages if msg["role"] != "system"]
                        
                        response = requests.post(
                            st.session_state.settings["api_url"],
                            json={
                                "model": st.session_state.settings["model"],
                                "messages": messages_for_api,
                                "temperature": st.session_state.settings["temperature"],
                                "stream": False
                            },
                            timeout=30
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            assistant_message = result.get("message", {}).get("content", "응답을 받지 못했습니다.")
                            st.markdown(assistant_message)
                            
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": assistant_message
                            })
                        else:
                            st.error(f"❌ API 오류 (상태코드: {response.status_code}): {response.text}")
                    except Exception as e:
                        st.error(f"❌ 오류 발생: {str(e)}")
        
        # 대화 초기화 버튼
        if st.sidebar.button("대화 초기화"):
            st.session_state.messages = [
                {"role": "system", "content": st.session_state.settings["system_prompt"]}
            ]
            st.rerun()
    except Exception as e:
        st.error(f"❌ API 연결 오류: {str(e)}")


elif menu == "⚙️ 설정":
    st.header("⚙️ 설정")
    
    # 세션 상태 초기화
    if "settings" not in st.session_state:
        st.session_state.settings = DEFAULT_SETTINGS.copy()
    
    st.subheader("🌐 Ollama API 설정")
    
    api_url = st.text_input(
        "Ollama API URL",
        value=st.session_state.settings["api_url"],
        key="api_url_input",
        help="기본값: http://localhost:11434/api/chat"
    )
    st.session_state.settings["api_url"] = api_url
    
    st.divider()
    st.subheader("🤖 모델 설정")
    
    model = st.selectbox(
        "모델 선택",
        options=["qwen3.5", "llama2", "mistral", "neural-chat"],
        index=["qwen3.5", "llama2", "mistral", "neural-chat"].index(st.session_state.settings["model"]),
        key="model_select"
    )
    st.session_state.settings["model"] = model
    
    temperature = st.slider(
        "Temperature (창의성 조정)",
        min_value=0.0,
        max_value=2.0,
        value=st.session_state.settings["temperature"],
        step=0.1,
        help="0에 가까울수록 일관성 있고, 높을수록 창의적인 응답"
    )
    st.session_state.settings["temperature"] = temperature
    
    st.divider()
    st.subheader("📝 시스템 프롬프트")
    
    system_prompt = st.text_area(
        "시스템 프롬프트",
        value=st.session_state.settings["system_prompt"],
        height=100,
        help="AI의 역할과 행동 방식을 정의합니다"
    )
    st.session_state.settings["system_prompt"] = system_prompt
    
    st.divider()
    st.subheader("📋 현재 설정 요약")
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("모델", st.session_state.settings["model"])
        st.metric("Temperature", f"{st.session_state.settings['temperature']:.1f}")
    with col2:
        st.metric("API URL", st.session_state.settings["api_url"])
        st.metric("프롬프트", "설정됨")
    
    # 기본값 초기화 버튼
    if st.button("🔄 기본값으로 초기화", use_container_width=True):
        st.session_state.settings = DEFAULT_SETTINGS.copy()
        st.info("기본값으로 초기화되었습니다.")
        st.rerun()


elif menu == "ℹ️ 정보":
    st.header("정보")
    st.write("이 애플리케이션은 Streamlit의 기본 기능을 시연합니다.")
    st.markdown("""
    ### 주요 기능
    - 사이드바 메뉴 네비게이션
    - 다양한 페이지 구성
    - 데이터 표시 및 시각화
    - 사용자 입력 처리
    """)

# 사이드바 하단 정보
st.sidebar.divider()
st.sidebar.write("📌 사이드바 정보")
st.sidebar.write("현재 선택된 메뉴: " + menu)
