"""Run this after adding the bot to a group (and sending at least one message there)
to print out that group's chat ID for GROUP_IDS in config.py."""
import requests

from config import BOT_TOKEN


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set. Add it to your .env file.")

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    seen = {}
    for update in data.get("result", []):
        message = update.get("message") or update.get("channel_post")
        if not message:
            continue
        chat = message["chat"]
        if chat["type"] in ("group", "supergroup", "channel"):
            seen[chat["id"]] = chat.get("title", "")

    if not seen:
        print("No group/channel chats found. Add the bot to a group, send a message there, then rerun.")
        return

    print("Found chats:")
    for chat_id, title in seen.items():
        print(f"{chat_id}\t{title}")


if __name__ == "__main__":
    main()
