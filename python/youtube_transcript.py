"""Print captions for YouTube videos, up to $0.05 per run."""
import argparse
import sys

from _runs import run_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("videos", nargs="+", help="YouTube URLs or IDs")
args = parser.parse_args()
rows = run_rows("youtube-transcripts", {
    "videos": args.videos, "languages": ["en"], "speechToText": False, "maxVideosPerSource": 1,
}, "0.05")
sys.stdout.reconfigure(encoding="utf-8")
for item in rows:
    print(item.get("title") or item.get("source") or item.get("videoId"), item.get("url", ""))
    print(item.get("text") or item.get("error") or "No captions", end="\n\n")
