#!/usr/bin/env python3
"""Small Tkinter desktop app for sending a Telegram message."""

from __future__ import annotations

import json
import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def load_dotenv(path: Path = Path(".env")) -> None:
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


def send_message(token: str, chat_id: str, text: str) -> None:
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    request = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Avoid displaying Telegram's request URL because it contains the bot token.
        try:
            details = json.loads(exc.read().decode("utf-8", errors="replace"))
            reason = details.get("description", f"HTTP {exc.code}")
        except (ValueError, OSError):
            reason = f"HTTP {exc.code}"
        raise RuntimeError(reason) from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"Network error: {exc.reason if hasattr(exc, 'reason') else exc}") from None
    if not result.get("ok"):
        raise RuntimeError(result.get("description", "Telegram API error"))


class SenderApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        root.title("Say-hello · Telegram Sender")
        root.geometry("520x440")
        root.minsize(460, 400)

        load_dotenv()
        self.token = tk.StringVar(value=os.getenv("TELEGRAM_BOT_TOKEN", ""))
        self.chat_id = tk.StringVar(value=os.getenv("TELEGRAM_CHAT_ID", ""))
        self.status = tk.StringVar(value="填写配置和消息，然后点击发送。")

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)

        ttk.Label(frame, text="Telegram 消息发送", font=("Segoe UI", 16, "bold")).grid(
            row=0, column=0, sticky="w", pady=(0, 14)
        )
        ttk.Label(frame, text="Bot Token").grid(row=1, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.token, show="•").grid(
            row=2, column=0, sticky="ew", pady=(4, 10)
        )
        ttk.Label(frame, text="Chat ID").grid(row=3, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.chat_id).grid(
            row=4, column=0, sticky="ew", pady=(4, 10)
        )
        ttk.Label(frame, text="消息内容").grid(row=5, column=0, sticky="w")
        self.message = tk.Text(frame, height=8, wrap="word", font=("Segoe UI", 10))
        self.message.grid(row=6, column=0, sticky="nsew", pady=(4, 12))
        frame.rowconfigure(6, weight=1)

        buttons = ttk.Frame(frame)
        buttons.grid(row=7, column=0, sticky="ew")
        self.save_button = ttk.Button(buttons, text="保存配置", command=self.save_config)
        self.save_button.pack(side="left")
        self.send_button = ttk.Button(buttons, text="发送", command=self.send)
        self.send_button.pack(side="right")

        ttk.Label(frame, textvariable=self.status, wraplength=480).grid(
            row=8, column=0, sticky="w", pady=(12, 0)
        )

    def save_config(self) -> None:
        token = self.token.get().strip()
        chat_id = self.chat_id.get().strip()
        if not token or not chat_id:
            messagebox.showwarning("缺少配置", "请填写 Bot Token 和 Chat ID。")
            return
        Path(".env").write_text(
            f"TELEGRAM_BOT_TOKEN={token}\nTELEGRAM_CHAT_ID={chat_id}\n",
            encoding="utf-8",
        )
        self.status.set("配置已保存在本机 .env 文件中。")

    def send(self) -> None:
        token = self.token.get().strip()
        chat_id = self.chat_id.get().strip()
        text = self.message.get("1.0", "end").strip()
        if not token or not chat_id or not text:
            messagebox.showwarning("信息不完整", "请填写 Token、Chat ID 和消息内容。")
            return

        self.send_button.config(state="disabled")
        self.status.set("正在发送…")

        def worker() -> None:
            try:
                send_message(token, chat_id, text)
            except RuntimeError as exc:
                self.root.after(0, lambda: self.finish(str(exc)))
            else:
                self.root.after(0, lambda: self.finish("发送成功。", clear=True))

        threading.Thread(target=worker, daemon=True).start()

    def finish(self, status: str, clear: bool = False) -> None:
        self.send_button.config(state="normal")
        self.status.set(status)
        if clear:
            self.message.delete("1.0", "end")


def main() -> None:
    root = tk.Tk()
    SenderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
