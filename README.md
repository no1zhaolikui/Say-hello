# Telegram Message Sender

A small Windows desktop app for sending text messages to a Telegram chat using the official Bot API.

## Requirements

- Python 3.10+ from python.org (includes Tkinter)
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- The target chat ID (or a group/channel ID where the bot is allowed to post)

## Start the desktop app

1. Download or clone this repository to your PC.
2. Double-click `启动发送器.bat`.
3. Enter your Bot Token, Chat ID, and message.
4. Click **发送**. Click **保存配置** to keep the credentials in the local `.env` file for next time.

The app uses Python's standard library and has no third-party dependencies. You can also use `python send_message.py "message"` if you prefer the command line.

## Find the chat ID

Start a conversation with your bot and send it a message. Open this address locally, replacing the placeholder with your token:

`https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`

Find the `message.chat.id` value. Never share the token or commit it to GitHub. If the result is empty, send another message to the bot and refresh.

## Security

- `.env` is ignored by Git and stays on your PC.
- If a token was shared publicly, revoke it with @BotFather and use a new token.
- The bot must be allowed to message the target chat. For groups/channels, add it and grant the needed permission.
- Telegram Bot API calls go to `api.telegram.org`.
