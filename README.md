# lh-streamlit-renderer

LH 빅데이터 포털의 AI 검색 분석 기능에서 사용하는 **Parametric Universal Renderer**.

단일 Streamlit 앱이 URL 파라미터로 주입된 `DashboardSpec`을 받아 새 대시보드처럼
렌더링한다. 새 대시보드가 필요할 때마다 앱을 재배포하지 않고, Vercel(Next.js) 측에서
spec만 바꿔 동일한 앱을 iframe으로 띄운다.

## URL 파라미터

| 이름   | 설명                                                     |
|--------|---------------------------------------------------------|
| `spec` | base64url(DashboardSpec JSON)                            |
| `data` | Vercel Blob signed URL (csv/xlsx/txt)                    |
| `exp`  | 만료 unix timestamp                                      |
| `token`| HMAC-SHA256(`spec\|data\|exp`, SHARED_SECRET)            |

`embed=true&embed_options=show_padding,hide_footer` 는 선택.

## 로컬 실행

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export SHARED_SECRET=$(python -c 'import secrets; print(secrets.token_hex(32))')
streamlit run streamlit_app.py
```

## 테스트

```bash
source .venv/bin/activate
PYTHONPATH=. pytest tests/ -v
```

## 배포 (Streamlit Community Cloud)

1. `github.com/idaeho/lh-streamlit-renderer` 푸시
2. https://share.streamlit.io → New app
3. Repository: `idaeho/lh-streamlit-renderer`, Branch: `main`, Main file: `streamlit_app.py`
4. App URL: `lh-renderer` (전체: `https://lh-renderer.streamlit.app`)
5. Advanced settings → Secrets:
   ```toml
   SHARED_SECRET = "<Vercel STREAMLIT_SHARED_SECRET 와 동일한 32byte hex>"
   ```
6. Deploy

## 헬스체크

```
https://lh-renderer.streamlit.app/?__health=1
```

## 구조

```
lh-streamlit-renderer/
├── streamlit_app.py       # 엔트리포인트
├── requirements.txt
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── lib/
│   ├── verify.py          # HMAC 검증
│   ├── loader.py          # Blob URL → DataFrame
│   ├── renderer.py        # ChartSpec → plotly figure
│   └── themes.py          # modern/classic/dark + 레이아웃
└── tests/
```
