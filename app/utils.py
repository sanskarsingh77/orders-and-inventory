import hmac, hashlib, os, time

REPLAY_WINDOW_SECONDS = 5 * 60  # 5 minutes

def verify_hmac(raw_body: bytes, signature: str, secret_env_var: str = "WEBHOOK_SECRET") -> bool:
    secret = os.getenv(secret_env_var, "").encode()
    if not secret or not signature:
        return False
    computed_sig = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(computed_sig, signature)

def prevent_replay(timestamp_header: str) -> bool:
    try:
        ts = int(timestamp_header)
    except Exception:
        return False
    now = int(time.time())
    return abs(now - ts) <= REPLAY_WINDOW_SECONDS
