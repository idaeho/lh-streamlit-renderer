import os
import streamlit as st

# SCC는 secrets.toml의 SHARED_SECRET를 환경변수로 노출하지 않으므로
# st.secrets에서 읽어 환경변수로 주입한다 (verify.py가 환경변수 사용).
try:
    if "SHARED_SECRET" in st.secrets and not os.environ.get("SHARED_SECRET"):
        os.environ["SHARED_SECRET"] = st.secrets["SHARED_SECRET"]
except Exception:
    # 로컬 실행 시 secrets.toml이 없어도 환경변수가 있으면 동작
    pass

from lib.verify import verify_and_decode
from lib.loader import load_dataframe
from lib.renderer import render_chart, render_kpi_row
from lib.themes import apply_theme, get_layout

st.set_page_config(page_title="LH 분석 렌더러", layout="wide")

# 헬스체크 모드
qp = st.query_params
if qp.get("__health") == "1":
    st.write("ok")
    st.stop()

required = ("spec", "data", "exp", "token")
missing = [k for k in required if k not in qp]
if missing:
    st.error(f"필수 파라미터 누락: {', '.join(missing)}")
    st.stop()

try:
    spec = verify_and_decode(qp["spec"], qp["data"], int(qp["exp"]), qp["token"])
except ValueError as e:
    st.error(f"세션이 만료되었거나 올바르지 않습니다: {e}")
    st.stop()

try:
    df = load_dataframe(qp["data"])
except Exception as e:
    st.error(f"데이터를 불러오지 못했습니다: {e}")
    st.stop()

apply_theme(spec.get("style", "modern"))
st.title(spec.get("title", "분석 결과"))
if spec.get("summary"):
    st.markdown(spec["summary"])

if spec.get("kpis"):
    render_kpi_row(spec["kpis"])

cols_iter = get_layout(spec.get("layout", "report-stack"))
for chart in spec.get("charts", []):
    with next(cols_iter):
        try:
            fig = render_chart(df, chart)
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"차트 렌더 실패 ({chart.get('id')}): {e}")
