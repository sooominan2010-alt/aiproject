
import streamlit as st
import random
import re
from google import genai

# -----------------------------
# Page settings
# -----------------------------
st.set_page_config(
    page_title="소감문 다이어리",
    page_icon="🌷",
    layout="centered"
)

# -----------------------------
# Pastel diary design
# -----------------------------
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
    color: #70566f;
}

p, label, span {
    color: #65566b;
}

div[data-testid="stForm"] {
    background: rgba(255,255,255,0.75);
    border: 1px solid #f0dce9;
    border-radius: 20px;
    padding: 22px;
}

div[data-testid="stButton"] button {
    background: #dca8c7;
    color: white;
    border: none;
    border-radius: 14px;
    font-weight: bold;
    padding: 0.7rem 1rem;
}

div[data-testid="stButton"] button:hover {
    background: #c58db2;
    color: white;
}

div[data-testid="stDownloadButton"] button {
    background: #b9cce8;
    color: #4d5c78;
    border-radius: 12px;
    border: none;
}

div[data-testid="stTextArea"] textarea {
    background-color: #fffafd;
    border-radius: 12px;
}

div[data-testid="stTextInput"] input {
    background-color: #fffafd;
    border-radius: 12px;
}

div[data-testid="stNumberInput"] input {
    background-color: #fffafd;
    border-radius: 12px;
}

.diary-title {
    text-align: center;
    color: #9d7195;
    font-size: 36px;
    font-weight: 800;
}

.diary-subtitle {
    text-align: center;
    color: #a18ba7;
    font-size: 16px;
    margin-bottom: 25px;
}

.word-card {
    background: rgba(255,255,255,0.8);
    border: 1px solid #f0dce9;
    border-radius: 15px;
    padding: 14px;
    margin-bottom: 10px;
}

.small-note {
    color: #a18ba7;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# Word list: 30 words
# -----------------------------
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

# -----------------------------
# Header
# -----------------------------
st.markdown(
    '<div class="diary-title">🌷 나의 소감문 다이어리</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="diary-subtitle">'
    '오늘의 배움과 마음을 예쁜 글로 기록해 보세요.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()

# -----------------------------
# Input form
# -----------------------------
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

    st.markdown("### 💐 소감문에 넣을 단어 선택")

    st.caption(
        "아래 30개 단어 중 원하는 단어를 선택하세요. "
        "최소 5개, 최대 20개가 소감문에 사용됩니다."
    )

    selected_words = st.multiselect(
        "단어 선택",
        options=list(WORD_DATA.keys()),
        format_func=lambda word: f"{word} — {WORD_DATA[word]}",
        placeholder="소감문에 넣고 싶은 단어를 선택하세요."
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

# -----------------------------
# Generate essay
# -----------------------------
if submit:

    if not education_name.strip():
        st.warning("교육명을 입력해주세요.")

    else:
        # Automatically adjust selected words
        words = selected_words.copy()

        # If fewer than 5 words, randomly add words
        if len(words) < 5:
            remaining_words = [
                word for word in WORD_DATA.keys()
                if word not in words
            ]

            needed = 5 - len(words)

            words.extend(
                random.sample(remaining_words, needed)
            )

        # If more than 20 words, randomly reduce
        if len(words) > 20:
            words = random.sample(words, 20)

        st.info(
            f"소감문에 사용할 단어: {len(words)}개"
        )

        st.write("**사용할 단어:**")
        st.write(", ".join(words))

        # Get API key from Streamlit Secrets
        try:
            api_key = st.secrets["gemini_api"]

        except Exception:
            st.error(
                "Gemini API 키를 찾을 수 없습니다. "
                "Streamlit Cloud의 Settings → Secrets에서 "
                "gemini_api 설정을 확인해주세요."
            )
            st.stop()

        # Prompt
        prompt = f"""
너는 고등학생의 교육 소감문을 작성하는 도우미야.

다음 조건에 맞춰 자연스러운 한국어 소감문을 작성해줘.

[교육명]
{education_name}

[목표 글자 수]
약 {target_length}자 (공백 포함)

[반드시 포함할 단어]
{", ".join(words)}

[사용자가 직접 작성한 소감]
{personal_feeling if personal_feeling.strip() else "사용자가 별도로 입력한 소감은 없음"}

작성 조건:
1. 교육명과 선택한 단어를 중심으로 작성한다.
2. 선택한 단어를 모두 자연스럽게 포함한다.
3. 단어의 뜻을 고려하여 문맥에 맞게 사용한다.
4. 개인 소감이 입력되었다면 그 내용을 중심으로 반영한다.
5. 개인 소감이 입력되지 않았다면 교육명과 단어를 바탕으로 작성한다.
6. 고등학생이 직접 작성한 것처럼 자연스럽고 진솔하게 작성한다.
7. 지나치게 어려운 표현이나 과장된 표현은 사용하지 않는다.
8. 제목, 설명, 인사말 없이 소감문 본문만 출력한다.
9. 목표 글자 수에 최대한 가깝게 작성한다.
10. 공백을 포함한 글자 수를 기준으로 한다.
"""

        with st.spinner("🌸 소감문을 작성하고 있어요..."):

            try:
                client = genai.Client(api_key=api_key)

                response = client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=prompt
                )

                essay = response.text.strip()

                if not essay:
                    st.error("소감문이 생성되지 않았습니다.")
                    st.stop()

                st.session_state["generated_essay"] = essay
                st.session_state["essay_words"] = words
                st.session_state["essay_education"] = education_name

            except Exception as e:
                st.error(
                    "소감문 작성 중 오류가 발생했습니다. "
                    "API 키와 Gemini 모델 사용 가능 여부를 확인해주세요."
                )
                st.caption(str(e))

# -----------------------------
# Display result
# -----------------------------
if "generated_essay" in st.session_state:

    st.divider()

    st.subheader("💌 완성된 소감문")

    essay = st.session_state["generated_essay"]

    st.text_area(
        "소감문",
        value=essay,
        height=350,
        key="essay_result"
    )

    # Character count including spaces
    character_count = len(essay)

    st.metric(
        "현재 글자 수 (공백 포함)",
        f"{character_count}자"
    )

    st.caption(
        "Gemini가 작성한 글자 수는 목표 글자 수와 "
        "조금 차이가 날 수 있습니다."
    )

    st.markdown("### 🌼 사용한 단어")

    st.write(
        ", ".join(st.session_state["essay_words"])
    )

    st.download_button(
        label="📥 소감문 TXT 파일 다운로드",
        data=essay,
        file_name="소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    if st.button("🔄 새 소감문 작성", use_container_width=True):
        del st.session_state["generated_essay"]
        st.rerun()

st.divider()

st.markdown(
    '<p class="small-note" style="text-align:center;">'
    '오늘의 배움이 내일의 성장으로 🌱'
    '</p>',
    unsafe_allow_html=True
)

