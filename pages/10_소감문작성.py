
import streamlit as st
import random
from google import genai

# =====================================
# 페이지 설정
# =====================================
st.set_page_config(
    page_title="소감문 다이어리",
    page_icon="🌷",
    layout="centered"
)

# =====================================
# 디자인
# =====================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,
        #fff5f8 0%,
        #f9f2ff 50%,
        #f0f7ff 100%
    );
}

.main .block-container {
    max-width: 850px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #805f7d;
}

p, label {
    color: #65566b;
}

div[data-testid="stForm"] {
    background: rgba(255,255,255,0.8);
    border: 1px solid #f0dce9;
    border-radius: 20px;
    padding: 22px;
}

div[data-testid="stButton"] button,
div[data-testid="stFormSubmitButton"] button {
    background: #dca8c7;
    color: white;
    border: none;
    border-radius: 14px;
    font-weight: bold;
    padding: 0.7rem 1rem;
}

div[data-testid="stButton"] button:hover,
div[data-testid="stFormSubmitButton"] button:hover {
    background: #c58db2;
    color: white;
}

div[data-testid="stDownloadButton"] button {
    background: #b9cce8;
    color: #4d5c78;
    border-radius: 12px;
    border: none;
}

div[data-testid="stTextArea"] textarea,
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input {
    background-color: #fffafd;
    border-radius: 12px;
}

.diary-subtitle {
    text-align: center;
    color: #a18ba7;
    font-size: 16px;
    margin-bottom: 25px;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# 단어 30개
# =====================================
WORD_DATA = {
    "뿌듯함": "보람을 느껴 마음이 가득 차는 느낌",
    "감동적": "크게 느껴 마음이 움직임",
    "인상적": "마음속에 깊이 새겨질 만큼 뚜렷함",
    "설렘": "마음이 가라앉지 않고 들떠서 두근거림",
    "벅차오름": "감동이나 기쁨 따위가 마음에 가득 차오름",
    "신선함": "새롭고 산뜻한 느낌",
    "흥미로움": "재미나 관심을 끄는 면이 있음",
    "경이로움": "놀랍고 신기함",
    "감사함": "고맙게 여기는 마음",
    "뜻깊음": "의미나 가치가 매우 깊음",

    "깨달음": "사물의 이치나 도리를 환히 앎",
    "성장": "몸이나 마음이 자라서 성숙해짐",
    "성찰": "자기의 마음을 반성하고 살핌",
    "터득": "깊이 생각하여 이치를 깨달아 앎",
    "확장": "생각이나 시야 등의 범위가 넓어짐",
    "통찰력": "예리한 관찰력으로 사물을 꿰뚫어 보는 능력",
    "전환점": "어떤 계기로 상태나 방향이 바뀌는 시점",
    "시야": "사물을 보고 이해하는 범위",
    "배움": "새로운 지식이나 교훈을 얻음",
    "가치관": "사물이나 현상에 대해 지니는 평가적 태도",

    "열정": "어떤 일에 열렬한 애정을 가지고 열중하는 마음",
    "도전": "정면으로 맞서거나 새로운 일에 뛰어듦",
    "노력": "목적을 이루기 위하여 몸과 마음을 다하여 애씀",
    "실천": "생각한 바를 실제로 행함",
    "다짐": "앞으로의 일에 대하여 마음을 단단히 먹음",
    "꾸준함": "한결같이 부지런하고 끈기가 있음",
    "적극적": "스스로 나아가 움직이려는 태도",
    "협력": "힘을 합하여 서로 도움",
    "책임감": "맡은 임무나 의무를 중히 여기는 마음",
    "밑거름": "어떤 일을 이루는 데 기초가 되는 바탕"
}

# =====================================
# 제목
# =====================================
st.markdown(
    "<h1 style='text-align:center;color:#9d7195;'>"
    "🌷 나의 소감문 다이어리</h1>",
    unsafe_allow_html=True
)

st.markdown(
    "<p class='diary-subtitle'>"
    "오늘의 배움과 마음을 예쁜 글로 기록해 보세요."
    "</p>",
    unsafe_allow_html=True
)

st.divider()

# =====================================
# 입력 화면
# =====================================
st.subheader("📝 소감문 정보")

with st.form("diary_form"):

    education_name = st.text_input(
        "교육명",
        placeholder="예: 다문화 이해 교육"
    )

    target_length = st.number_input(
        "소감문 글자 수 (공백 포함)",
        min_value=100,
        max_value=2000,
        value=500,
        step=50
    )

    st.markdown("### 💐 소감문에 넣을 단어")

    st.caption(
        "30개 단어 중 원하는 단어를 선택하세요. "
        "최소 5개, 최대 20개가 사용됩니다."
    )

    selected_words = st.multiselect(
        "단어 선택",
        options=list(WORD_DATA.keys()),
        format_func=lambda word:
            f"{word} — {WORD_DATA[word]}"
    )

    st.caption(
        f"현재 선택한 단어: {len(selected_words)}개"
    )

    personal_feeling = st.text_area(
        "나의 간단한 소감 (선택 사항)",
        placeholder="교육을 듣고 느낀 점이나 기억에 남는 내용을 적어보세요.",
        height=120
    )

    submit = st.form_submit_button(
        "✨ 소감문 작성하기",
        use_container_width=True
    )

# =====================================
# Gemini 소감문 생성
# =====================================
if submit:

    if not education_name.strip():
        st.warning("교육명을 입력해주세요.")

    else:

        # 선택 단어 자동 조정
        words = selected_words.copy()

        # 5개 미만이면 랜덤 추가
        if len(words) < 5:

            remaining_words = [
                word for word in WORD_DATA.keys()
                if word not in words
            ]

            needed = 5 - len(words)

            words.extend(
                random.sample(remaining_words, needed)
            )

        # 20개 초과면 랜덤으로 20개 선택
        if len(words) > 20:
            words = random.sample(words, 20)

        st.info(
            f"소감문에 사용할 단어: {len(words)}개"
        )

        st.write("**사용할 단어**")
        st.write(", ".join(words))

        # API 키 가져오기
        try:
            api_key = st.secrets["gemini_api"]

        except Exception:
            st.error(
                "Gemini API 키를 찾을 수 없습니다. "
                "Streamlit Cloud의 Settings → Secrets에서 "
                "gemini_api 설정을 확인해주세요."
            )
            st.stop()

        # Gemini 프롬프트
        prompt = f"""
너는 고등학생의 교육 소감문 작성을 도와주는 AI야.

다음 조건에 맞춰 자연스러운 한국어 소감문을 작성해줘.

교육명:
{education_name}

목표 글자 수:
약 {target_length}자 (공백 포함)

반드시 포함할 단어:
{", ".join(words)}

사용자가 직접 입력한 소감:
{personal_feeling if personal_feeling.strip() else "별도 입력 없음"}

작성 조건:
1. 교육명과 선택한 단어를 중심으로 작성한다.
2. 선택한 단어를 모두 자연스럽게 포함한다.
3. 단어의 뜻을 고려하여 문맥에 맞게 사용한다.
4. 사용자의 소감이 있다면 그 내용을 중심으로 반영한다.
5. 소감이 없다면 교육명과 단어를 바탕으로 작성한다.
6. 고등학생이 직접 쓴 것처럼 자연스럽고 진솔하게 작성한다.
7. 지나치게 어려운 표현이나 과장된 표현은 사용하지 않는다.
8. 제목이나 설명 없이 소감문 본문만 출력한다.
9. 목표 글자 수에 최대한 가깝게 작성한다.
10. 공백을 포함한 글자 수를 기준으로 한다.
"""

        with st.spinner("🌸 소감문을 작성하고 있어요..."):

            try:
                # Google Gemini 공식 SDK
                client = genai.Client(
                    api_key=api_key
                )

                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )

                essay = response.text.strip()

                if not essay:
                    st.error(
                        "소감문이 생성되지 않았습니다. "
                        "다시 시도해주세요."
                    )
                    st.stop()

                st.session_state["generated_essay"] = essay
                st.session_state["essay_words"] = words
                st.session_state["essay_education"] = education_name

            except Exception:
                st.error(
                    "Gemini 소감문 작성 중 오류가 발생했습니다."
                )

                st.info(
                    "API 키, Gemini 모델 사용 가능 여부, "
                    "인터넷 연결을 확인해주세요."
                )

# =====================================
# 결과 표시
# =====================================
if "generated_essay" in st.session_state:

    st.divider()

    st.subheader("💌 완성된 소감문")

    essay = st.session_state["generated_essay"]

    edited_essay = st.text_area(
        "소감문을 확인하고 자유롭게 수정하세요.",
        value=essay,
        height=350,
        key="essay_edit"
    )

    # 공백 포함 글자 수
    character_count = len(edited_essay)

    st.metric(
        "현재 글자 수 (공백 포함)",
        f"{character_count}자"
    )

    st.caption(
        "목표 글자 수와 실제 글자 수는 조금 차이가 날 수 있습니다."
    )

    st.markdown("### 🌼 사용한 단어")

    st.write(
        ", ".join(st.session_state["essay_words"])
    )

    # 수정한 글 다운로드
    st.download_button(
        label="📥 소감문 TXT 파일 다운로드",
        data=edited_essay,
        file_name="소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button(
        "🔄 새 소감문 작성",
        use_container_width=True
    ):

        for key in [
            "generated_essay",
            "essay_words",
            "essay_education",
            "essay_edit"
        ]:
            if key in st.session_state:
                del st.session_state[key]

        st.rerun()

st.divider()

st.markdown(
    "<p style='text-align:center;color:#a18ba7;'>"
    "오늘의 배움이 내일의 성장으로 🌱"
    "</p>",
    unsafe_allow_html=True
)
