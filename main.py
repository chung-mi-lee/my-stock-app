
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ==========================================
# 1. 페이지 기본 설정
# ==========================================

st.set_page_config(
    page_title="나의 주식 대시보드",
    page_icon="📈",
    layout="wide"
)

# ==========================================
# 2. 따뜻한 느낌의 디자인 CSS
# ==========================================

st.markdown("""
<style>
    /* 전체 배경 */
    .stApp {
        background-color: #FAF7F0;
        color: #493C32;
    }

    /* 메인 영역 */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1200px;
    }

    /* 제목 */
    h1 {
        color: #594638 !important;
        font-weight: 800 !important;
    }

    h2, h3 {
        color: #715943 !important;
    }

    /* 설명 문구 */
    .description {
        color: #8C7B6B;
        font-size: 16px;
        margin-bottom: 25px;
    }

    /* 지표 카드 */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #EDE3D5;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 3px 10px rgba(80, 60, 40, 0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #8C7B6B;
        font-size: 15px;
    }

    div[data-testid="stMetricValue"] {
        color: #594638;
        font-weight: bold;
    }

    /* 입력창 */
    div[data-testid="stTextInput"] input {
        background-color: white;
        border-radius: 10px;
        border: 1px solid #E3D6C5;
    }

    /* 안내 메시지 */
    .stAlert {
        border-radius: 12px;
    }

    /* 푸터 */
    .footer {
        text-align: center;
        color: #A99A89;
        font-size: 13px;
        margin-top: 50px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. 주식 데이터 가져오기
# ==========================================

@st.cache_data(ttl=600)
def get_stock_data(stock_code):
    """
    yfinance를 이용하여 최근 1년 주가 데이터를 가져오는 함수
    10분 동안 데이터를 캐시에 저장하여 반복 조회를 줄임
    """

    # 종목 객체 생성
    stock = yf.Ticker(stock_code)

    # 최근 1년 주가 데이터 다운로드
    df = stock.history(period="1y", auto_adjust=True)

    # 데이터가 없는 경우 빈 데이터 반환
    if df.empty:
        return None, None

    # 현재가와 1년 전 가격 계산
    current_price = float(df["Close"].iloc[-1])
    first_price = float(df["Close"].iloc[0])

    # 1년 등락률 계산
    change_rate = ((current_price - first_price) / first_price) * 100

    return df, {
        "current_price": current_price,
        "first_price": first_price,
        "change_rate": change_rate
    }


# ==========================================
# 4. 가격 표시 형식
# ==========================================

def format_price(price, currency):
    """통화에 따라 가격 표시 형식을 다르게 설정"""

    if currency == "KRW":
        return f"₩{price:,.0f}"

    elif currency == "USD":
        return f"${price:,.2f}"

    else:
        return f"{price:,.2f} {currency}"


# ==========================================
# 5. 상단 제목 및 설명
# ==========================================

st.title("📈 나의 주식 대시보드")

st.markdown("""
<div class="description">
    관심 있는 주식 종목을 검색하고 최근 1년간의 주가 흐름을 확인해 보세요.
    <br>
    국내 주식과 미국 주식 모두 조회할 수 있습니다.
</div>
""", unsafe_allow_html=True)

st.divider()


# ==========================================
# 6. 종목 입력창
# ==========================================

st.subheader("🔍 관심 종목 검색")

col1, col2 = st.columns([4, 1])

with col1:
    stock_code = st.text_input(
        "주식 종목 코드",
        value="005930.KS",
        placeholder="예: 005930.KS 또는 AAPL",
        help="한국 주식은 005930.KS, 미국 주식은 AAPL처럼 입력하세요."
    ).strip().upper()

with col2:
    st.markdown("<div style='height: 28px'></div>", unsafe_allow_html=True)
    search_button = st.button(
        "주가 조회하기 🔎",
        use_container_width=True,
        type="primary"
    )

# 처음 접속했을 때도 기본 종목을 보여주도록 설정
if "last_stock_code" not in st.session_state:
    st.session_state.last_stock_code = "005930.KS"

# 조회 버튼을 눌렀을 때 종목 코드 저장
if search_button:
    if stock_code:
        st.session_state.last_stock_code = stock_code
    else:
        st.warning("종목 코드를 입력해 주세요.")

# 현재 조회할 종목
selected_code = st.session_state.last_stock_code


# ==========================================
# 7. 주가 데이터 조회 및 화면 출력
# ==========================================

if selected_code:

    with st.spinner("📊 주가 데이터를 불러오는 중입니다..."):

        try:
            df, stock_info = get_stock_data(selected_code)

            if df is None or stock_info is None:

                st.error(
                    "해당 종목의 주가 데이터를 찾을 수 없습니다. "
                    "종목 코드를 다시 확인해 주세요."
                )

            else:

                # 통화 정보 확인
                currency = yf.Ticker(selected_code).fast_info.get(
                    "currency", "USD"
                )

                # 종목 이름 가져오기
                try:
                    stock_name = yf.Ticker(selected_code).info.get(
                        "longName", selected_code
                    )
                except Exception:
                    stock_name = selected_code

                # 가격 및 등락률
                current_price = stock_info["current_price"]
                first_price = stock_info["first_price"]
                change_rate = stock_info["change_rate"]

                # ==================================
                # 8. 종목 정보 표시
                # ==================================

                st.divider()

                st.subheader(f"🏷️ {stock_name}")

                st.caption(
                    f"종목 코드: {selected_code}  |  "
                    f"조회 기간: {df.index[0].strftime('%Y-%m-%d')} ~ "
                    f"{df.index[-1].strftime('%Y-%m-%d')}"
                )

                # 지표 카드 2개
                metric1, metric2 = st.columns(2)

                with metric1:
                    st.metric(
                        label="💰 현재가",
                        value=format_price(current_price, currency),
                        help="가장 최근 거래일의 종가입니다."
                    )

                with metric2:
                    st.metric(
                        label="📊 1년 등락률",
                        value=f"{change_rate:+.2f}%",
                        delta=f"{change_rate:+.2f}%",
                        delta_color="normal",
                        help="최근 1년 데이터의 첫 거래일 종가와 마지막 거래일 종가를 비교한 값입니다."
                    )

                # ==================================
                # 9. 주가 그래프
                # ==================================

                st.markdown("---")
                st.subheader("📉 최근 1년 주가 그래프")

                # Plotly 그래프 생성
                fig = go.Figure()

                fig.add_trace(
                    go.Scatter(
                        x=df.index,
                        y=df["Close"],
                        mode="lines",
                        name="종가",
                        line=dict(
                            color="#B9825B",
                            width=2.5
                        ),
                        fill="tozeroy",
                        fillcolor="rgba(185, 130, 91, 0.10)",
                        hovertemplate=(
                            "%{x|%Y-%m-%d}<br>"
                            "주가: %{y:,.2f}<extra></extra>"
                        )
                    )
                )

                # 그래프 디자인 설정
                fig.update_layout(
                    height=480,
                    margin=dict(l=20, r=20, t=30, b=20),
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    hovermode="x unified",
                    showlegend=False,
                    xaxis=dict(
                        title="날짜",
                        showgrid=False,
                        linecolor="#EDE3D5"
                    ),
                    yaxis=dict(
                        title=f"주가 ({currency})",
                        gridcolor="#F1ECE5",
                        tickformat=",.2f"
                    ),
                    font=dict(
                        family="Arial, sans-serif",
                        color="#715943"
                    )
                )

                # Streamlit 화면에 그래프 출력
                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # ==================================
                # 10. 간단한 주가 정보
                # ==================================

                st.markdown("---")
                st.subheader("📋 주가 정보 요약")

                info1, info2, info3 = st.columns(3)

                with info1:
                    st.metric(
                        "1년 전 첫 거래일 종가",
                        format_price(first_price, currency)
                    )

                with info2:
                    st.metric(
                        "최고가",
                        format_price(float(df["High"].max()), currency)
                    )

                with info3:
                    st.metric(
                        "최저가",
                        format_price(float(df["Low"].min()), currency)
                    )

                # 데이터 안내
                st.caption(
                    "※ 주가는 Yahoo Finance에서 제공하는 데이터입니다. "
                    "최근 거래일 및 시장 상황에 따라 실제 실시간 가격과 차이가 있을 수 있습니다."
                )

        except Exception as e:

            st.error(
                "주가 정보를 가져오는 중 오류가 발생했습니다."
            )

            st.info(
                "종목 코드가 올바른지 확인하거나 잠시 후 다시 시도해 주세요."
            )

            # 개발자가 오류 원인을 확인할 수 있도록 출력
            with st.expander("오류 상세 내용 확인"):
                st.code(str(e))


# ==========================================
# 11. 하단 안내 문구
# ==========================================

st.markdown("""
<div class="footer">
    📈 나의 주식 대시보드
    <br>
    본 서비스는 주가 정보 확인을 위한 학습용 앱이며 투자 권유가 아닙니다.
    <br>
    Data provided by Yahoo Finance
</div>
""", unsafe_allow_html=True)
