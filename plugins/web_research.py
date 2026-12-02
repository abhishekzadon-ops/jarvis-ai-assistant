import asyncio
import re
from crawl4ai import AsyncWebCrawler
import brain

async def _fetch_markdown(url: str) -> str:
    """Crawl a live webpage and return clean Markdown text."""
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url=url)
        return (result.markdown or "")[:3500]

def handle(text: str):
    """Plugin: triggered by 'read https://...' or 'summarize https://...'."""
    lower = text.lower()
    if not any(word in lower for word in ("read ", "summarize ", "crawl ")):
        return None

    match = re.search(r"https?://\S+", text)
    if not match:
        return None

    url = match.group(0).rstrip(".,)")
    print(f"  [Crawl4AI fetching {url}...]")

    try:
        markdown = asyncio.run(_fetch_markdown(url))
    except Exception as e:
        return f"Could not fetch that webpage: {e}"

    if not markdown.strip():
        return "I opened the page, but could not extract readable text."

    prompt = [
        {
            "role": "system",
            "content": "Summarize this webpage clearly in 2-3 short spoken sentences.",
        },
        {
            "role": "user",
            "content": f"URL: {url}\n\nContent:\n{markdown}",
        },
    ]
    summary, mode = brain.think(prompt)
    print(f"  [Summarized via {mode}]")
    return summary