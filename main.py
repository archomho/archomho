import asyncio
import logging
from datetime import datetime

from telegram import Bot

from config import BOT_TOKEN
from state import load_state, save_state, reset_if_new_day
from scheduler import build_daily_schedule
from news_fetcher import get_news_items
from post_builder import build_post
from bot import send_post

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

CHECK_INTERVAL_SECONDS = 30


async def run():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not set. Add it to your .env file.")

    telegram_bot = Bot(token=BOT_TOKEN)
    state = reset_if_new_day(load_state())
    news_cache = []

    while True:
        state = reset_if_new_day(state)
        if not state["schedule"]:
            state["schedule"] = build_daily_schedule()
            save_state(state)
            logger.info("Built schedule with %d posts for today", len(state["schedule"]))

        now = datetime.now()
        due = [s for s in state["schedule"] if not s["sent"] and datetime.fromisoformat(s["time"]) <= now]

        for slot in due:
            if not news_cache:
                news_cache = get_news_items()
            if not news_cache:
                logger.warning("No news available, skipping this slot")
                slot["sent"] = True
                save_state(state)
                continue

            news_item = news_cache.pop()
            if news_item["url"] in state["seen_news_urls"]:
                continue

            text = build_post(news_item)
            ok = await send_post(telegram_bot, slot["group_id"], text)
            slot["sent"] = True
            if ok:
                state["seen_news_urls"].append(news_item["url"])
                logger.info("Posted to %s", slot["group_id"])
            else:
                logger.warning("Failed to post to %s", slot["group_id"])

            save_state(state)
            await asyncio.sleep(2)  # small gap between sends, avoids flooding Telegram

        await asyncio.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    asyncio.run(run())
