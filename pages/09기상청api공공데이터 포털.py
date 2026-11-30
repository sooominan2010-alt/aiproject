
import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import unquote

# ----------------------------------
# 1. 기본 설정
# ----------------------------------
st.set_page_config(
    page_title="기상청 날씨 예보",
    page_icon="🌤️",
    layout="wide"
)

KST = ZoneInfo("Asia/Seoul")
API_URL = (
    "https://apis.data.go.kr/1360000/"
    "VilageFcstInfoService_2.0/getVilageFcst"
)

# ----------------------------------
# 2. 지역별 기상청 격자 좌표
# (nx, ny)
# ----------------------------------
REGIONS = {
    "서울특별시": {
        "종로구": (60, 127), "중구": (60, 127),
        "용산구": (60, 126), "성동구": (61, 127),
        "광진구": (62, 126), "동대문구": (61, 127),
        "중랑구": (62, 128), "성북구": (61, 127),
        "강북구": (61, 128), "도봉구": (61, 129),
        "노원구": (61, 129), "은평구": (59, 127),
        "서대문구": (59, 127), "마포구": (59, 127),
        "양천구": (58, 126), "강서구": (58, 126),
        "구로구": (58, 125), "금천구": (59, 124),
        "영등포구": (58, 126), "동작구": (59, 125),
        "관악구": (59, 125), "서초구": (61, 125),
        "강남구": (61, 126), "송파구": (62, 126),
        "강동구": (62, 126)
    },
    "경기도": {
        "수원시": (60, 121), "성남시": (63, 124),
        "의정부시": (61, 130), "안양시": (59, 123),
        "부천시": (57, 125), "광명시": (58, 125),
        "평택시": (62, 114), "동두천시": (61, 134),
        "안산시": (58, 121), "고양시": (57, 128),
        "과천시": (60, 124), "구리시": (62, 127),
        "남양주시": (64, 128), "오산시": (62, 118),
        "시흥시": (57, 123), "군포시": (59, 122),
        "의왕시": (60, 122), "하남시": (64, 126),
        "용인시": (64, 119), "파주시": (56, 131),
        "이천시": (68, 121), "안성시": (65, 115),
        "김포시": (55, 128), "화성시": (57, 119),
        "광주시": (65, 123), "양주시": (61, 131),
        "포천시": (64, 134), "여주시": (71, 121),
        "연천군": (61, 138), "가평군": (69, 133),
        "양평군": (69, 125)
    },
    "인천광역시": {
        "중구": (54, 125), "동구": (54, 125),
        "미추홀구": (54, 124), "연수구": (55, 123),
        "남동구": (56, 124), "부평구": (55, 125),
        "계양구": (56, 126), "서구": (54, 126),
        "강화군": (51, 130), "옹진군": (54, 124)
    },
    "부산광역시": {
        "중구": (97, 74), "서구": (97, 74),
        "동구": (98, 75), "영도구": (98, 74),
        "부산진구": (97, 75), "동래구": (98, 76),
        "남구": (98, 75), "북구": (96, 76),
        "해운대구": (99, 75), "사하구": (96, 74),
        "금정구": (98, 77), "강서구": (96, 76),
        "연제구": (98, 76), "수영구": (99, 75),
        "사상구": (96, 75), "기장군": (100, 77)
    },
    "대구광역시": {
        "중구": (89, 90), "동구": (90, 91),
        "서구": (88, 90), "남구": (89, 90),
        "북구": (89, 91), "수성구": (89, 90),
        "달서구": (87, 88), "달성군": (86, 88),
        "군위군": (90, 97)
    },
    "대전광역시": {
        "동구": (68, 100), "중구": (68, 100),
        "서구": (67, 100), "유성구": (67, 101),
        "대덕구": (68, 101)
    },
    "광주광역시": {
        "동구": (60, 74), "서구": (59, 74),
        "남구": (59, 73), "북구": (59, 75),
        "광산구": (57, 74)
    },
    "울산광역시": {
        "중구": (102, 84), "남구": (102, 84),
        "동구": (104, 83), "북구": (103, 85),
        "울주군": (101, 83)
    },
    "세종특별자치시": {
        "세종시": (66, 103)
    },
    "강원특별자치도": {
        "춘천시": (73, 134), "원주시": (76, 122),
        "강릉시": (92, 131), "동해시": (97, 127),
        "태백시": (95, 119), "속초시": (87, 141),
        "삼척시": (98, 125), "홍천군": (75, 130),
        "횡성군": (77, 125), "영월군": (86, 119),
        "평창군": (84, 123), "정선군": (89, 123),
        "철원군": (65, 139), "화천군": (72, 139),
        "양구군": (77, 139), "인제군": (80, 138),
        "고성군": (85, 145), "양양군": (88, 138)
    },
    "충청북도": {
        "청주시": (69, 106), "충주시": (76, 114),
        "제천시": (81, 118), "보은군": (73, 103),
        "옥천군": (71, 99), "영동군": (74, 97),
        "증평군": (71, 110), "진천군": (68, 111),
        "괴산군": (74, 111), "음성군": (72, 113),
        "단양군": (84, 115)
    },
    "충청남도": {
        "천안시": (63, 110), "공주시": (63, 102),
        "보령시": (54, 100), "아산시": (60, 110),
        "서산시": (51, 110), "논산시": (62, 97),
        "계룡시": (65, 99), "당진시": (54, 112),
        "금산군": (69, 95), "부여군": (59, 99),
        "서천군": (55, 94), "청양군": (57, 103),
        "홍성군": (55, 106), "예산군": (58, 107),
        "태안군": (48, 109)
    },
    "전북특별자치도": {
        "전주시": (63, 89), "군산시": (56, 92),
        "익산시": (60, 91), "정읍시": (58, 83),
        "남원시": (68, 80), "김제시": (59, 88),
        "완주군": (63, 89), "진안군": (68, 88),
        "무주군": (72, 93), "장수군": (70, 85),
        "임실군": (66, 84), "순창군": (63, 79),
        "고창군": (56, 80), "부안군": (56, 87)
    },
    "전라남도": {
        "목포시": (50, 67), "여수시": (73, 66),
        "순천시": (70, 70), "나주시": (56, 71),
        "광양시": (73, 70), "담양군": (61, 78),
        "곡성군": (66, 77), "구례군": (69, 75),
        "고흥군": (66, 62), "보성군": (62, 66),
        "화순군": (61, 72), "장흥군": (59, 64),
        "강진군": (57, 63), "해남군": (54, 61),
        "영암군": (56, 66), "무안군": (52, 71),
        "함평군": (51, 70), "영광군": (52, 77),
        "장성군": (57, 77), "완도군": (57, 56),
        "진도군": (48, 59), "신안군": (50, 66)
    },
    "경상북도": {
        "포항시": (102, 94), "경주시": (100, 91),
        "김천시": (80, 96), "안동시": (91, 106),
        "구미시": (84, 96), "영주시": (89, 111),
        "영천시": (95, 93), "상주시": (81, 102),
        "문경시": (81, 106), "경산시": (91, 90),
        "의성군": (90, 101), "청송군": (96, 103),
        "영양군": (97, 108), "영덕군": (102, 103),
        "청도군": (91, 86), "고령군": (83, 87),
        "성주군": (83, 91), "칠곡군": (85, 93),
        "예천군": (86, 107), "봉화군": (90, 113),
        "울진군": (102, 115), "울릉군": (127, 127)
    },
    "경상남도": {
        "창원시": (90, 77), "진주시": (81, 75),
        "통영시": (87, 68), "사천시": (80, 71),
        "김해시": (95, 77), "밀양시": (92, 83),
        "거제시": (90, 69), "양산시": (97, 79),
        "의령군": (83, 78), "함안군": (86, 77),
        "창녕군": (87, 83), "고성군": (85, 71),
        "남해군": (77, 68), "하동군": (74, 73),
        "산청군": (76, 80), "함양군": (74, 82),
        "거창군": (77, 86), "합천군": (81, 84)
    },
    "제주특별자치도": {
        "제주시": (53, 38), "서귀포시": (52, 33)
    }
}

# ----------------------------------
# 3. 기상청 발표 시각 계산
# ----------------------------------
def get_base_datetime():
    now = datetime.now(KST) - timedelta(minutes=10)

    for hour in [23, 20, 17, 14, 11, 8, 5, 2]:
        candidate = now.replace(
            hour=hour, minute=0, second=0, microsecond=0
        )
        if candidate <= now:
            return candidate

    yesterday = now - timedelta(days=1)
    return yesterday.replace(
        hour=23, minute=0, second=0, microsecond=0
    )


# ----------------------------------
# 4. 기상청 API 호출
# ----------------------------------
@st.cache_data(ttl=600, show_spinner=False)
def fetch_weather(api_key, nx, ny):
    base = get_base_datetime()

    params = {
        "serviceKey": api_key,
        "pageNo": 1,
        "numOfRows": 1000,
        "dataType": "JSON",
        "base_date": base.strftime("%Y%m%d"),
        "base_time": base.strftime("%H00"),
        "nx": nx,
        "ny": ny
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=20
    )
    response.raise_for_status()

    data = response.json()
    header = data["response"]["header"]

    if header["resultCode"] != "00":
        raise ValueError(header.get("resultMsg", "API 오류"))

    items = data["response"]["body"]["items"]["item"]

    if not items:
        raise ValueError("예보 데이터가 없습니다.")

    return pd.DataFrame(items)


# ----------------------------------
# 5. 날씨 상태 변환
# ----------------------------------
def get_weather_status(sky, pty):
    pty = str(pty)
    sky = str(sky)

    if pty == "1":
        return "🌧️", "비"
    elif pty == "2":
        return "🌨️", "비/눈"
    elif pty == "3":
        return "❄️", "눈"
    elif pty == "4":
        return "🌦️", "소나기"
    elif pty == "5":
        return "🌧️", "빗방울"
    elif pty == "6":
        return "🌨️", "빗방울/눈날림"
    elif pty == "7":
        return "❄️", "눈날림"

    if sky == "1":
        return "☀️", "맑음"
    elif sky == "3":
        return "🌤️", "구름 많음"
    elif sky == "4":
        return "☁️", "흐림"

    return "🌤️", "정보 없음"


# ----------------------------------
# 6. 예보 데이터 정리
# ----------------------------------
def organize_weather(df):
    result = {}

    for _, row in df.iterrows():
        date = str(row["fcstDate"])
        time = str(row["fcstTime"])
        category = str(row["category"])
        value = str(row["fcstValue"])

        if date not in result:
            result[date] = {}

        if time not in result[date]:
            result[date][time] = {}

        result[date][time][category] = value

    return result


def find_daily_high_low(df, date, day_data):
    # TMX, TMN은 날짜별 최고/최저 기온 예보
    tmx_values = []
    tmn_values = []

    for _, row in df.iterrows():
        if str(row["fcstDate"]) != date:
            continue

        category = str(row["category"])
        value = str(row["fcstValue"])

        if category == "TMX":
            try:
                tmx_values.append(float(value))
            except ValueError:
                pass

        elif category == "TMN":
            try:
                tmn_values.append(float(value))
            except ValueError:
                pass

    # 최고·최저 기온 항목이 없으면 TMP로 보완
    temps = []

    for values in day_data.values():
        if "TMP" in values:
            try:
                temps.append(float(values["TMP"]))
            except ValueError:
                pass

    high = max(tmx_values) if tmx_values else (
        max(temps) if temps else None
    )
    low = min(tmn_values) if tmn_values else (
        min(temps) if temps else None
    )

    return high, low


# ----------------------------------
# 7. 페이지 디자인
# ----------------------------------
st.markdown("""
<style>
    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #17365D;
        margin-bottom: 5px;
    }

    .sub-title {
        color: #667085;
        font-size: 14px;
        margin-bottom: 20px;
    }

    .weather-card {
        background: #F1F6FC;
        border: 1px solid #D8E4F0;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        min-height: 155px;
    }

    .weather-card h2 {
        color: #17365D;
        font-size: 19px;
        margin: 0;
    }

    .weather-card .temp {
        color: #17365D;
        font-size: 34px;
        font-weight: 800;
        margin: 12px 0;
    }

    .weather-card .detail {
        color: #475467;
        font-size: 14px;
    }

    .section-title {
        color: #17365D;
        font-size: 22px;
        font-weight: 750;
        border-bottom: 2px solid #1F5D99;
        padding-bottom: 10px;
        margin-top: 28px;
    }

    [data-testid="stMetricValue"] {
        color: #17365D;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# 8. 메인 화면
# ----------------------------------
st.markdown(
    '<div class="main-title">🌤️ 기상청 지역별 날씨 예보</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    '기상청 단기예보 데이터를 활용한 지역별 날씨 정보'
    '</div>',
    unsafe_allow_html=True
)

now = datetime.now(KST)

st.caption(
    f"기준 날짜: {now.strftime('%Y년 %m월 %d일')} "
    f"({['월','화','수','목','금','토','일'][now.weekday()]})"
)

# ----------------------------------
# 9. 지역 선택
# ----------------------------------
st.markdown("### 📍 지역 선택")

col1, col2 = st.columns(2)

with col1:
    province = st.selectbox(
        "시·도 선택",
        list(REGIONS.keys())
    )

with col2:
    district = st.selectbox(
        "시·군·구 선택",
        list(REGIONS[province].keys())
    )

nx, ny = REGIONS[province][district]

# ----------------------------------
# 10. API 키 확인 및 데이터 조회
# ----------------------------------
api_key = st.secrets.get("kma_api", "")

if not api_key:
    st.error(
        "API 키를 찾을 수 없습니다. "
        "Streamlit Secrets에 kma_api를 등록해 주세요."
    )
    st.stop()

try:
    with st.spinner("기상청 날씨 정보를 가져오는 중입니다..."):
        df = fetch_weather(
            unquote(api_key.strip()),
            nx,
            ny
        )

    weather_data = organize_weather(df)

except requests.exceptions.Timeout:
    st.error("기상청 서버 응답 시간이 초과되었습니다. 잠시 후 다시 시도해 주세요.")
    st.stop()

except requests.exceptions.RequestException as e:
    st.error(f"API 통신 오류: {e}")
    st.stop()

except (KeyError, ValueError) as e:
    st.error(f"날씨 데이터를 불러오지 못했습니다: {e}")
    st.info(
        "API 활용 승인 상태, 인증키, 일일 호출량을 확인해 주세요."
    )
    st.stop()

except Exception as e:
    st.error(f"예상하지 못한 오류가 발생했습니다: {e}")
    st.stop()


# ----------------------------------
# 11. 오늘 최고·최저 기온
# ----------------------------------
today = now.strftime("%Y%m%d")
today_data = weather_data.get(today, {})

high, low = find_daily_high_low(
    df, today, today_data
)

st.markdown(
    f'<div class="section-title">📍 {province} {district} 오늘의 날씨</div>',
    unsafe_allow_html=True
)

st.write("")

c1, c2 = st.columns(2)

with c1:
    if high is not None:
        st.metric(
            label="☀️ 오늘 최고 기온",
            value=f"{high:.1f} °C"
        )
    else:
        st.metric("☀️ 오늘 최고 기온", "정보 없음")

with c2:
    if low is not None:
        st.metric(
            label="❄️ 오늘 최저 기온",
            value=f"{low:.1f} °C"
        )
    else:
        st.metric("❄️ 오늘 최저 기온", "정보 없음")


# ----------------------------------
# 12. 3일 예보
# ----------------------------------
st.markdown(
    '<div class="section-title">📅 3일간 상세 예보</div>',
    unsafe_allow_html=True
)

periods = [
    ("아침", 8),
    ("정오", 13),
    ("저녁", 19)
]

day_names = ["오늘", "내일", "모레"]

for day_offset in range(3):
    target_date = (now + timedelta(days=day_offset)).strftime("%Y%m%d")
    day_data = weather_data.get(target_date, {})

    display_date = datetime.strptime(
        target_date, "%Y%m%d"
    ).strftime("%m월 %d일")

    st.markdown(
        f"### {day_names[day_offset]} · {display_date}"
    )

    if not day_data:
        st.warning("해당 날짜의 예보 자료가 없습니다.")
        continue

    cards = st.columns(3)

    for i, (period_name, target_hour) in enumerate(periods):
        # 각 시간대에서 목표 시각에 가장 가까운 예보 선택
        available_times = list(day_data.keys())

        if not available_times:
            continue

        selected_time = min(
            available_times,
            key=lambda t: abs(
                int(t[:2]) + int(t[2:4]) / 60 - target_hour
            )
        )

        values = day_data[selected_time]

        temp = values.get("TMP", "-")
        sky = values.get("SKY", "1")
        pty = values.get("PTY", "0")
        pop = values.get("POP", "-")
        pcp = values.get("PCP", "-")
        reh = values.get("REH", "-")
        wsd = values.get("WSD", "-")

        icon, status = get_weather_status(sky, pty)

        with cards[i]:
            st.markdown(
                f"""
                <div class="weather-card">
                    <h2>{period_name}</h2>
                    <div style="font-size:38px; margin-top:10px;">
                        {icon}
                    </div>
                    <div class="temp">{temp}°C</div>
                    <div class="detail">{status}</div>
                    <div class="detail">
                        예보 시각 {selected_time[:2]}:{selected_time[2:]}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            def clean_value(value, unit=""):
                if value in ["-", "None", "nan", "정보 없음"]:
                    return "정보 없음"
                return f"{value}{unit}"

            st.markdown(
                f"""
                <div style="
                    background:#FFFFFF;
                    border:1px solid #E4E7EC;
                    border-radius:10px;
                    padding:12px;
                    margin-top:8px;
                    font-size:14px;
                    line-height:2.0;
                ">
                    🌧️ 강수확률: {clean_value(pop, '%')}<br>
                    💧 강수량: {clean_value(pcp, '')}<br>
                    💦 습도: {clean_value(reh, '%')}<br>
                    💨 풍속: {clean_value(wsd, ' m/s')}
                </div>
                """,
                unsafe_allow_html=True
            )

    st.divider()


# ----------------------------------
# 13. 데이터 출처
# ----------------------------------
st.markdown("### 📡 데이터 출처")

st.info(
    "본 웹앱은 기상청 단기예보 조회서비스의 "
    "공공데이터를 활용합니다. "
    "예보는 기상청 발표 상황에 따라 변경될 수 있습니다."
)

st.caption(
    f"지역 격자 좌표: NX={nx}, NY={ny} | "
    f"최종 조회 기준: {now.strftime('%Y-%m-%d %H:%M')}"
)

if st.button("🔄 날씨 정보 새로고침"):
    st.cache_data.clear()
    st.rerun()
