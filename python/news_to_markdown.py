"""Today's news on a topic as one Markdown file for an LLM: each article's full text under its title, source,
date and the publisher's URL, from Google News by keyword (with its operators) or section.

    python news_to_markdown.py "artificial intelligence" 20
"""
import os
import sys

from apify_client import ApifyClient

sys.stdout.reconfigure(encoding="utf-8")  # titles come in any script; a Windows console's code page fails on most
query, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20
client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("pikoulas/google-news").call(logger=None, run_input={
    "queries": [query],  # or "topics": ["TECHNOLOGY"]
    "timeRange": "1d",
    "maxArticlesPerQuery": count,
    "includeText": True,  # each article read off the publisher's page
    "country": "US",
    "language": "en",
})
with open("news.md", "w", encoding="utf-8") as out:
    out.write(f"# News: {query}\n\n")
    for item in client.dataset(run.default_dataset_id).iterate_items():
        if item.get("text"):  # paywalled articles and refusing sites come without text, saying why in textError
            out.write(f"## {item['title']}\n{item['source']}, {item['publishedAt']}, {item['url']}\n\n{item['text']}\n\n")
        print(item["title"], "|", item.get("wordCount") or item.get("textError"))
