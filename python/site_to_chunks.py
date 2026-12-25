"""A news site's or blog's newest articles as chunks.jsonl, one chunk of about 200 words a line with the
article's title, URL and date, for any embedding model and vector store. With `onlyNew`, a daily run adds
only the articles no earlier run gave.

    python site_to_chunks.py https://techcrunch.com 50
"""
import json
import os
import re
import sys

from apify_client import ApifyClient

sys.stdout.reconfigure(encoding="utf-8")  # titles come in any script; a Windows console's code page fails on most
site, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 50
client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("pikoulas/article-extractor").call(logger=None, run_input={
    "sites": [site],  # its articles found through the feeds and sitemaps it declares
    "maxArticlesPerSite": count,
    "format": "markdown",
    "onlyNew": True,
})


def chunks(text: str, words: int = 200) -> list[str]:
    out, cur = [], []
    for sentence in re.split(r"(?<=[.!?])\s+", text) if text else []:
        cur.append(sentence)
        if sum(len(s.split()) for s in cur) >= words:
            out.append(" ".join(cur))
            cur = []
    return out + ([" ".join(cur)] if cur else [])  # no text, no chunks: a paywalled article says why in `error`


with open("chunks.jsonl", "a", encoding="utf-8") as out:
    for item in client.dataset(run.default_dataset_id).iterate_items():
        for i, c in enumerate(chunks(item.get("text") or "")):
            out.write(json.dumps({"id": f"{item['url']}#{i}", "text": c,
                                  "metadata": {"title": item["title"], "url": item["url"],
                                               "publishedAt": item.get("publishedAt")}}, ensure_ascii=False) + "\n")
        print(item["title"], "|", item.get("error") or f"{item.get('wordCount')} words")
