"""Check one podcast for a new episode. Limit each run to $0.50."""
import argparse
import re
from pathlib import Path

from _runs import run_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("show", help="Podcast name, Apple Podcasts show URL or RSS feed")
args = parser.parse_args()
rows = run_rows("podcast-transcripts", {
    "podcasts": [args.show], "maxEpisodes": 1, "onlyNewEpisodes": True,
}, "0.50")
for item in rows:
    if item.get("text"):
        date = (item.get("publishedAt") or "undated")[:10]
        title = (item.get("episodeTitle") or "podcast")[:80]
        path = Path(re.sub(r'[^\w .-]+', "-", f"{date} {title}") + ".txt")
        path.write_text(item["text"], "utf8")
        print("saved" if item.get("isComplete", True) else "partial", path)
    else:
        print(item.get("noTranscriptReason") or item.get("error") or "No transcript")
