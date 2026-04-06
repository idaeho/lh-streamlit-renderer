import os
import hmac
import hashlib
import base64
import json
import time

HMAC_ALGO = "sha256"

def _b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)

def verify_and_decode(spec_b64: str, data: str, exp: int, token: str) -> dict:
    secret_hex = os.environ.get("SHARED_SECRET")
    if not secret_hex:
        raise ValueError("invalid: SHARED_SECRET not configured")
    if int(time.time()) > int(exp):
        raise ValueError("expired")
    msg = f"{spec_b64}|{data}|{int(exp)}".encode()
    expected = hmac.new(bytes.fromhex(secret_hex), msg, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, token):
        raise ValueError("invalid token")
    try:
        spec = json.loads(_b64url_decode(spec_b64).decode())
    except Exception as e:
        raise ValueError(f"invalid spec: {e}")
    if spec.get("version") != "1":
        raise ValueError("invalid spec: unsupported version")
    return spec
