"""Compare TikTok caption hooks for one profile, up to $0.05 per run."""
import argparse
import sys

from _runs import count, profile, run_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("profile", type=lambda value: profile(value, 24), help="TikTok username or @handle")
parser.add_argument("limit", nargs="?", type=int, default=5)
args = parser.parse_args()
if args.limit < 1:
    parser.error("The profile limit must be positive.")

rows = run_rows("tiktok-transcripts", {
    "profiles": [args.profile], "maxVideosPerProfile": args.limit,
    "includeTimestamps": True, "speechToText": False,
}, "0.05")
sys.stdout.reconfigure(encoding="utf-8")
for post in sorted(rows, key=lambda row: row["views"] if row.get("views") is not None else -1, reverse=True):
    print(post.get("url") or post.get("input"), post.get("createdAt", ""))
    print(f"  {count(post, 'views')} views, {count(post, 'likes')} likes, {count(post, 'shares')} shares")
    if not post.get("text"):
        print(" ", post.get("noTranscriptReason") or post.get("error") or "No transcript")
        continue
    opening = [s for s in post.get("segments", []) if s["start"] < 5]
    if opening:
        print(f"  Open {opening[0]['start']}–{opening[-1]['end']}s  {post['hook']}")
    else:
        print("  No caption before 5s")
    print("  Preview", post["text"][:300])
