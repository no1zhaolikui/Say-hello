#!/usr/bin/env python3
"""Send one text message with the Telegram Bot API."""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def load_dotenv(path: Path = Path(".env")) -> None:
    """Load simple KEY=VALUE entries without overriding existing environment."""
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def send_message(token: str, chat_id: str, text: str) -> dict:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> int:
    if len(sys.argv) < 2:
        print('Usage: python send_message.py "message text"', file=sys.stderr)
        return 2

    load_dotenv()
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print(
            "Set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID in .env or environment.",
            file=sys.stderr,
        )
        return 2

    message = " ".join(sys.argv[1:])
    try:
        result = send_message(token, chat_id, message)
    except urllib.error.HTTPError as exc:
        # Telegram may include details in the response body. Do not print the tokenized URL.
        try:
            details = exc.read().decode("utf-8", errors="replace")
        except OSError:
            details = str(exc)
        print(f"Telegram API returned HTTP {exc.code}: {details}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print(f"Could not reach Telegram API: {exc}", file=sys.stderr)
        return 1

    if not result.get("ok"):
        print(f"Telegram API error: {result}", file=sys.stderr)
        return 1
    print("Message sent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
