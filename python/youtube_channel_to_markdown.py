"""Write one Markdown file per captioned video in a channel, up to $0.05 per run.

    python youtube_channel_to_markdown.py @lexfridman 10
"""
import re
import sys
from pathlib import Path

from _runs import run_rows

channel, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10
if count < 1:
    raise SystemExit("Supply a positive video count.")
rows = run_rows("youtube-transcripts", {
    "channels": [channel], "maxVideosPerSource": count, "speechToText": False,
}, "0.05")
out = Path(re.sub(r"[^\w-]+", "-", channel.strip("@")) or "channel")
out.mkdir(exist_ok=True)
for item in rows:
    if not item.get("text"):
        continue
    title = item.get("title") or item["videoId"]
    name = re.sub(r"[^\w-]+", "-", title).strip("-")[:80]
    date = (item.get("publishedAt") or "undated")[:10]
    (out / f"{date}-{name}-{item['videoId']}.md").write_text(
        f"---\ntitle: {title!r}\nurl: {item['url']}\nchannel: {item.get('channel')!r}\n"
        f"published: {date}\n---\n\n{item['text']}\n", "utf8")
    print("saved", title)
