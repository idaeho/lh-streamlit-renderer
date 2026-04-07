import pandas as pd
from lib.renderer import render_chart

DF = pd.DataFrame({
    "region": ["서울","부산","서울","대구","서울"],
    "amount": [100, 200, 150, 80, 50],
    "ymd": pd.to_datetime(["2026-01-01","2026-01-02","2026-02-01","2026-02-15","2026-03-01"]),
})

def test_render_bar():
    spec = {"id":"c1","type":"bar","title":"지역별 합계",
            "x":{"field":"region"},"y":{"field":"amount","agg":"sum"},
            "topN": 3}
    fig = render_chart(DF, spec)
    assert fig.layout.title.text == "지역별 합계"
    assert len(fig.data) == 1

def test_render_pie():
    spec = {"id":"c2","type":"pie","title":"지역 비율",
            "x":{"field":"region"},"y":{"field":"amount","agg":"sum"}}
    fig = render_chart(DF, spec)
    assert fig.data[0].type == "pie"

def test_render_line_with_time_grain():
    spec = {"id":"c3","type":"line","title":"월별 추이",
            "x":{"field":"ymd"},"y":{"field":"amount","agg":"sum"},
            "timeGrain":"month"}
    fig = render_chart(DF, spec)
    assert fig.data[0].type == "scatter"  # plotly line == scatter mode
