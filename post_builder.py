import random

from config import TOP_KEYWORDS, KEYWORDS_PER_POST


def build_post(news_item):
    title = news_item["title"]
    url = news_item["url"]
    n = min(KEYWORDS_PER_POST, len(TOP_KEYWORDS))
    hashtags = random.sample(TOP_KEYWORDS, n)
    return f"{title}\n\n{url}\n\n{' '.join(hashtags)}"
