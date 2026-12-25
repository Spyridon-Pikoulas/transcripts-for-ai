# How to get news and articles as text for AI

Today's news on a topic, or a site's newest articles, as clean full text for an LLM, a RAG index or
an agent: no menus, ads or cookie banners, each article with its title, source, date and the
publisher's real URL. Two Actors on Apify do it, called from Python, JavaScript or curl:

- [Google News Scraper](https://apify.com/pikoulas/google-news): Google News by keyword (with its
  operators: `"exact phrase"`, `OR`, `-exclude`, `site:`) or section, in any country's edition, the
  publisher's URL instead of Google's redirect, and with `includeText` each article's full text.
  $2 per 1,000 articles, $1 more per 1,000 for the text.
- [Article Extractor](https://apify.com/pikoulas/article-extractor): any article URL, or a news
  site's or blog's newest articles, found through the feeds and sitemaps it declares, as plain text
  or Markdown. $0.50 per 1,000 articles.

Paywalled articles, and sites whose robots.txt refuses, come without text and say why (`error` or
`textError`); they aren't charged for the text.

## Step by step

1. Sign up at [apify.com](https://apify.com) (the free plan covers a first run) and copy your API
   token from **Settings → API & Integrations**.
2. `pip install apify-client`
3. Run:

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("pikoulas/google-news").call(logger=None, run_input={
    "queries": ["artificial intelligence"],  # or "topics": ["TECHNOLOGY"]
    "timeRange": "1d",
    "maxArticlesPerQuery": 20,
    "includeText": True,
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["title"], item["source"], item["url"])
    print(item.get("text") or item.get("textError"))
```

## A site's new articles, every day

Give Article Extractor a site and turn on `onlyNew`: the first run gives its newest articles, each
later run with the same `memory` only the ones no earlier run gave, so a daily schedule (cron, or
Apify's **Schedules**) keeps an index current and pays only for what's new. `keywords` keeps only
the articles that name one of them; `urlContains` one section of a site.

## Examples

- [`python/news_to_markdown.py`](../python/news_to_markdown.py): today's news on a topic, full
  text, in one `news.md` to hand to an LLM.
- [`python/site_to_chunks.py`](../python/site_to_chunks.py): a site's newest articles as chunks of
  about 200 words in `chunks.jsonl`, for embeddings, adding only new articles on each run.
