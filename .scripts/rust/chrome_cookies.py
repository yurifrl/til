#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Dump one domain's decrypted cookies from the Chrome profile on this Mac.

Chrome keeps cookies in <profile>/Cookies (or <profile>/Network/Cookies),
encrypted with a key derived from the "Chrome Safe Storage" Keychain item:
    key = PBKDF2-HMAC-SHA1(keychain_password, b"saltysalt", 1003, 16)
    value = AES-128-CBC(key, iv=b" " * 16, ciphertext after the "v10" prefix)
Chrome >= 130 prepends sha256(host_key) to the plaintext; it is stripped here.

The live DB is locked by a running Chrome, so it is read from a temp copy.
Only the derived key and the cookie values are secret: nothing is printed
except the JSON on stdout.

usage: chrome_cookies.py <domain> [profile]     # suffix, e.g. algoexpert.io
       from algoexpert.py: import chrome_cookies; chrome_cookies.dump(domain)
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_DIR = Path.home() / "Library" / "Application Support" / "Google" / "Chrome"
KDF_ITERATIONS = 1003
HOST_HASH_LEN = 32


def keychain_password() -> bytes:
    return subprocess.run(
        ["security", "find-generic-password", "-w", "-s", "Chrome Safe Storage"],
        check=True, capture_output=True,
    ).stdout.rstrip(b"\n")


def aes_key() -> bytes:
    return hashlib.pbkdf2_hmac("sha1", keychain_password(), b"saltysalt",
                               KDF_ITERATIONS, 16)


def _looks_like_text(raw: bytes) -> bool:
    return all(32 <= b < 127 for b in raw)


def decrypt(blob: bytes, key: bytes) -> str:
    if blob[:3] not in (b"v10", b"v11"):
        return blob.decode("utf-8", "replace")
    out = subprocess.run(
        ["openssl", "enc", "-aes-128-cbc", "-d", "-K", key.hex(),
         "-iv", (b" " * 16).hex()],
        input=blob[3:], capture_output=True,
    )
    if out.returncode != 0:
        return ""
    plain = out.stdout
    if len(plain) > HOST_HASH_LEN and not _looks_like_text(plain):
        plain = plain[HOST_HASH_LEN:]
    return plain.decode("utf-8", "replace")


def dump(domain: str, profile: str = "Default") -> list[dict]:
    """Decrypted cookies whose host matches <domain>."""
    src = next((p for p in (CHROME_DIR / profile / "Cookies",
                            CHROME_DIR / profile / "Network" / "Cookies")
                if p.exists()), None)
    if src is None:
        raise RuntimeError(f"no cookie DB under {CHROME_DIR / profile}")

    tmp = tempfile.mkdtemp()
    try:
        copy = Path(tmp) / "Cookies"
        shutil.copy2(src, copy)
        # Chrome writes the newest rows inside an open transaction; without the
        # rollback journal (or WAL) the copy shows a half-applied cookie set.
        for sidecar in ("-journal", "-wal", "-shm"):
            if src.with_name(src.name + sidecar).exists():
                shutil.copy2(src.with_name(src.name + sidecar),
                             copy.with_name(copy.name + sidecar))
        key = aes_key()
        rows = sqlite3.connect(copy).execute(
            "SELECT host_key, name, value, encrypted_value, path, is_secure, "
            "is_httponly, expires_utc FROM cookies WHERE host_key LIKE ?",
            (f"%{domain}%",),
        ).fetchall()
        return [
            {
                "domain": host_key,
                "name": name,
                "value": value or decrypt(enc, key),
                "path": path,
                "secure": bool(is_secure),
                "httpOnly": bool(is_httponly),
                "expires": (expires_utc // 1000000 - 11644473600) if expires_utc else 0,
            }
            for host_key, name, value, enc, path, is_secure, is_httponly, expires_utc in rows
            if (value or enc)
        ]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domain", help="cookie domain suffix, e.g. algoexpert.io")
    parser.add_argument("profile", nargs="?", default="Default",
                        help="Chrome profile directory (default: Default)")
    args = parser.parse_args()
    try:
        cookies = dump(args.domain.lstrip("."), args.profile)
    except RuntimeError as e:
        print(e, file=sys.stderr)
        return 1
    json.dump(cookies, sys.stdout)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
