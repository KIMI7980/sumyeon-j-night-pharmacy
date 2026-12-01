"""서울 심야 약국 조회 화면. 실행: python -m streamlit run app/dashboard.py"""

import pandas as pd
import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000/api/night-pharmacies"
DAYS = ["월요일", "화요일", "수요일", "목요일", "금요일", "토요일", "일요일", "공휴일"]
DISTRICTS = [
    "강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구",
    "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구",
    "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구",
]
POPULATION_BASES = {"전체 인구": "전체", "65세 이상": "65세이상", "9세 이하": "9세이하"}


def display_time(minute):
    days, clock = divmod(minute, 24 * 60)
    hour, minute = divmod(clock, 60)
    prefix = {0: "", 1: "익일 "}.get(days, f"+{days}일 ")
    return f"{prefix}{hour:02d}:{minute:02d}"


def show_dashboard():
    st.set_page_config(
        page_title="심야 약국을 어느 구에 열까?", page_icon=":material/local_pharmacy:", layout="wide"
    )
    st.title(":material/local_pharmacy: 심야 약국을 어느 구에 열까?")
    st.write("서울 25개 자치구의 심야 약국을 찾아보고, 인구 대비 공급을 비교하세요.")
    with st.form("night-search"):
        st.subheader(":material/tune: 조회 조건")
        day_col, time_col, base_col = st.columns([1, 2, 1], gap="medium")
        day = day_col.selectbox("요일", DAYS)
        minute = time_col.select_slider(
            "심야 기준 시각", options=range(20 * 60, 30 * 60 + 1, 30),
            value=22 * 60, format_func=display_time,
        )
        base = base_col.selectbox("인구 기준", list(POPULATION_BASES))
        st.caption("새벽 시각은 선택한 요일의 밤으로 계산합니다 (예: 월요일 + 익일 02:00 = 월요일 밤에서 화요일로 넘어가는 새벽 2시)")
        districts = st.multiselect("비교할 자치구", DISTRICTS, placeholder="선택하지 않으면 서울 전체")
        st.form_submit_button("조회", icon=":material/search:", type="primary")

    hour, minutes = divmod(minute, 60)
    params = {
        "day": DAYS.index(day) + 1, "time": f"{hour:02d}:{minutes:02d}",
        "population_base": POPULATION_BASES[base],
    }
    try:
        response = requests.get(API_URL, params=params, timeout=5)
    except requests.RequestException:
        st.error("API 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인해 주세요.")
        return

    if response.status_code == 422:
        detail = response.json().get("detail")
        if isinstance(detail, list):
            detail = " / ".join(f"{item['loc'][-1]}: {item['msg']}" for item in detail)
        st.warning(detail or "조회 조건을 확인해 주세요.")
        return
    if not response.ok:
        st.error(f"API 서버가 조회에 실패했습니다. (HTTP {response.status_code})")
        return

    result = response.json()
    if result["is_sample"]:
        st.warning("샘플 데이터로 조회 중입니다. 기준 데이터의 집계와 다를 수 있습니다.")
    if not result["count"]:
        st.info(result["message"] or "조건에 맞는 약국이 없습니다")
        return

    district_rows = pd.DataFrame(result["districts"])
    pharmacies = pd.DataFrame(result["pharmacies"])
    if districts:
        district_rows = district_rows[district_rows["gu"].isin(districts)]
        pharmacies = pharmacies[pharmacies["gu"].isin(districts)].copy()

    count_col, rate_col, area_col = st.columns(3, gap="medium")
    count_col.metric(":material/local_pharmacy: 영업 중인 약국", f"{len(pharmacies):,}곳", border=True)
    rate_col.metric(":material/monitoring: 서울 전체 10만 명당", f"{result['seoul_per_100k']:.2f}곳", border=True)
    area_col.metric(":material/location_on: 비교 자치구", f"{len(district_rows)}개 구", border=True)

    st.subheader(":material/bar_chart: 구별 심야 약국 비교")
    if pharmacies.empty:
        st.info("조건에 맞는 약국이 없습니다")
    district_table = district_rows.rename(columns={
        "gu": "자치구", "population": "인구", "pharmacy_count": "심야 약국 수",
        "per_100k": "10만 명당 약국 수", "rank": "서울 순위",
    })
    st.vega_lite_chart(district_table, {
        "height": max(250, len(district_table) * 28),
        "mark": {"type": "bar", "color": "#5EEAD4", "cornerRadiusEnd": 5},
        "encoding": {
            "x": {"field": "10만 명당 약국 수", "type": "quantitative", "scale": {"domainMin": 0}},
            "y": {"field": "자치구", "type": "nominal", "sort": district_table["자치구"].tolist(), "title": None},
            "tooltip": [
                {"field": "자치구", "type": "nominal"},
                {"field": "심야 약국 수", "type": "quantitative"},
                {"field": "10만 명당 약국 수", "type": "quantitative", "format": ".2f"},
            ],
        },
        "config": {"axis": {"labelFontSize": 16, "titleFontSize": 17}},
    }, width="stretch", alt="자치구별 인구 10만 명당 심야 약국 수")
    st.dataframe(district_table, hide_index=True, row_height=38, alt="자치구별 심야 약국 집계")

    st.subheader(":material/flag: 서울 전체 우선 검토 후보")
    for column, candidate, accent in zip(st.columns(3), result["candidates"], ("violet", "orange", "blue")):
        with column.container(border=True):
            st.markdown(f"**:{accent}[{candidate['rank']}위 · {candidate['gu']}]**")
            st.write(candidate["reason"])

    if pharmacies.empty:
        return

    st.subheader(":material/map: 심야 약국 지도")
    points = pharmacies.dropna(subset=["latitude", "longitude"])
    if points.empty:
        st.info("지도에 표시할 약국 좌표가 없습니다.")
    else:
        st.map(
            points, latitude="latitude", longitude="longitude", color="#14B8A6",
            height=620, alt="조회 조건에 맞는 서울 심야 약국 위치",
        )

    st.subheader(":material/list_alt: 심야 약국 목록")
    pharmacies["종료 시각"] = pharmacies["close_minute"].map(display_time)
    pharmacy_table = pharmacies[["gu", "name", "address", "종료 시각"]].rename(
        columns={"gu": "자치구", "name": "약국명", "address": "주소"}
    )
    st.dataframe(pharmacy_table, hide_index=True, row_height=38, alt="영업 중인 약국 이름, 주소, 종료 시각")


show_dashboard()
