# Telegram Message Sender

A small Python CLI for sending a text message to a Telegram chat using the official Bot API.

## Requirements

- Python 3.10+
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- The target chat ID (or channel username where the bot is allowed to post)

## Setup

Copy `.env.example` to `.env` and fill in the values:

```env
TELEGRAM_BOT_TOKEN=123456:replace_me
TELEGRAM_CHAT_ID=123456789
```

Keep `.env` private. It is ignored by Git.

## Send a message

Windows CMD:

```cmd
copy .env.example .env
notepad .env
python send_message.py "Hello from Say-hello!"
```

PowerShell:

```powershell
Copy-Item .env.example .env
notepad .env
python .\send_message.py "Hello from Say-hello!"
```

The script uses Python's standard library and has no third-party dependencies. It sends one message per run and prints Telegram's response status.

## Find the chat ID

Start a conversation with your bot and send it a message. Then open:

`https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`

Find the `message.chat.id` value. Never share the token or commit it to GitHub.

## Notes

- The bot must be allowed to message the target chat. For groups or channels, add the bot and grant the needed permission.
- Telegram Bot API calls go to `api.telegram.org`.
