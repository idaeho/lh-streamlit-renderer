import base64, hmac, hashlib, json, time
import pytest
from lib.verify import verify_and_decode, HMAC_ALGO

SECRET = "0" * 64  # 32byte hex

def _sign(spec_b64: str, data: str, exp: int) -> str:
    msg = f"{spec_b64}|{data}|{exp}".encode()
    return hmac.new(bytes.fromhex(SECRET), msg, hashlib.sha256).hexdigest()

def _b64(obj) -> str:
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).rstrip(b"=").decode()

def test_verify_and_decode_valid(monkeypatch):
    monkeypatch.setenv("SHARED_SECRET", SECRET)
    spec = {"version": "1", "style": "modern", "title": "t", "summary": "s",
            "layout": "grid-2x2", "charts": []}
    spec_b64 = _b64(spec)
    data = "https://blob.example/x.csv"
    exp = int(time.time()) + 600
    token = _sign(spec_b64, data, exp)
    out = verify_and_decode(spec_b64, data, exp, token)
    assert out["title"] == "t"

def test_verify_expired(monkeypatch):
    monkeypatch.setenv("SHARED_SECRET", SECRET)
    spec = {"version": "1", "style": "modern", "title": "t", "summary": "s",
            "layout": "grid-2x2", "charts": []}
    spec_b64 = _b64(spec)
    data = "https://blob.example/x.csv"
    exp = int(time.time()) - 1
    token = _sign(spec_b64, data, exp)
    with pytest.raises(ValueError, match="expired"):
        verify_and_decode(spec_b64, data, exp, token)

def test_verify_bad_token(monkeypatch):
    monkeypatch.setenv("SHARED_SECRET", SECRET)
    spec_b64 = _b64({"version": "1", "style": "modern", "title": "t",
                     "summary": "s", "layout": "grid-2x2", "charts": []})
    with pytest.raises(ValueError, match="invalid"):
        verify_and_decode(spec_b64, "https://x", int(time.time()) + 600, "deadbeef")
