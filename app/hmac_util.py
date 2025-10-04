import os
import getpass
import hashlib
import hmac
from typing import Optional
from .config import DEFAULT_SECRET_ENV, APP_NAME

def _fallback_key() -> bytes:
    # Fallback key generation using user and machine info
    composite = f"{getpass.getuser()}::{os.environ.get('COMPUTERNAME','UNKNOWN')}::{APP_NAME}"
    return hashlib.sha256(composite.encode("utf-8")).digest()

def get_secret_key() -> bytes:
    key = os.environ.get(DEFAULT_SECRET_ENV)
    if key:
        return key.encode("utf-8")
    return _fallback_key()

def sign_row(employee: str, start_iso: str, end_iso: Optional[str]) -> str:
    msg = f"{employee}|{start_iso}|{end_iso or ''}".encode("utf-8")
    return hmac.new(get_secret_key(), msg, hashlib.sha256).hexdigest()

def verify_row(employee: str, start_iso: str, end_iso: Optional[str], signature: str) -> bool:
    return hmac.compare_digest(sign_row(employee, start_iso, end_iso), signature)