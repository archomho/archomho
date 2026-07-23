"""Fetches crypto news to post. Uses CryptoPanic when an API key is configured,
falling back to CoinGecko's free trending endpoint (no key required) otherwise."""
import random
import requests

from config import CRYPTOPANIC_API_KEY

CRYPTOPANIC_URL = "https://cryptopanic.com/api/v1/posts/"
COINGECKO_TRENDING_URL = "https://api.coingecko.com/api/v3/search/trending"


def fetch_cryptopanic_news(limit=20):
    if not CRYPTOPANIC_API_KEY:
        return []
    params = {"auth_token": CRYPTOPANIC_API_KEY, "public": "true", "kind": "news"}
    try:
        resp = requests.get(CRYPTOPANIC_URL, params=params, timeout=10)
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except (requests.RequestException, ValueError):
        return []

    news = []
    for item in results[:limit]:
        title = item.get("title")
        url = item.get("url") or (item.get("source") or {}).get("url")
        if title and url:
            news.append({"title": title, "url": url})
    return news


def fetch_coingecko_trending():
    try:
        resp = requests.get(COINGECKO_TRENDING_URL, timeout=10)
        resp.raise_for_status()
        coins = resp.json().get("coins", [])
    except (requests.RequestException, ValueError):
        return []

    news = []
    for c in coins:
        item = c.get("item") or {}
        name = item.get("name")
        symbol = item.get("symbol")
        coin_id = item.get("id")
        if name and coin_id:
            news.append({
                "title": f"{name} ({(symbol or '').upper()}) is trending right now",
                "url": f"https://www.coingecko.com/en/coins/{coin_id}",
            })
    return news


def get_news_items(limit=20):
    news = fetch_cryptopanic_news(limit=limit)
    if not news:
        news = fetch_coingecko_trending()
    random.shuffle(news)
    return news
