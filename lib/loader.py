import io
import re
from urllib.parse import urlparse, unquote
import requests
import pandas as pd

MAX_BYTES = 100 * 1024 * 1024  # 100MB

def _ext_from_url(url: str) -> str:
    path = urlparse(url).path
    m = re.search(r"\.([a-zA-Z0-9]+)$", path)
    return m.group(1).lower() if m else ""

def _fetch_bytes(url: str) -> bytes:
    if url.startswith("file://"):
        local = unquote(urlparse(url).path)
        with open(local, "rb") as f:
            data = f.read(MAX_BYTES + 1)
    else:
        r = requests.get(url, timeout=30, stream=True)
        r.raise_for_status()
        data = b""
        for chunk in r.iter_content(chunk_size=64 * 1024):
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("file too large (>100MB)")
    if len(data) > MAX_BYTES:
        raise ValueError("file too large (>100MB)")
    return data

def load_dataframe(url: str) -> pd.DataFrame:
    ext = _ext_from_url(url)
    raw = _fetch_bytes(url)
    if ext == "csv" or ext == "txt":
        for enc in ("utf-8", "cp949", "euc-kr"):
            try:
                return pd.read_csv(io.BytesIO(raw), encoding=enc)
            except UnicodeDecodeError:
                continue
        raise ValueError("unsupported encoding")
    if ext in ("xlsx", "xls"):
        return pd.read_excel(io.BytesIO(raw))
    raise ValueError(f"unsupported extension: {ext}")
