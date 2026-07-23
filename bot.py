"""Thin wrapper around telegram.Bot.send_message with flood-control handling."""
import asyncio
import logging

from telegram import Bot
from telegram.error import RetryAfter, TelegramError

logger = logging.getLogger(__name__)


async def send_post(bot: Bot, chat_id: int, text: str, max_retries: int = 3) -> bool:
    for _ in range(max_retries):
        try:
            await bot.send_message(chat_id=chat_id, text=text)
            return True
        except RetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
        except TelegramError as e:
            logger.warning("Failed to send to %s: %s", chat_id, e)
            return False
    return False
