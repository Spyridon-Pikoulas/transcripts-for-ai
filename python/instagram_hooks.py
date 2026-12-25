"""Compare Reel openings and endings for one profile, up to $0.05 per run."""
import argparse
import sys

from _runs import count, profile, run_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("profile", type=lambda value: profile(value, 30), help="Instagram username or @handle")
parser.add_argument("limit", nargs="?", type=int, default=5)
args = parser.parse_args()
if args.limit < 1:
    parser.error("The profile limit must be positive.")

rows = run_rows("instagram-transcripts", {
    "profiles": [args.profile], "maxReelsPerProfile": args.limit,
    "model": "base", "reuseTranscripts": True,
    # Instagram refuses most profile listings from Apify's own servers.
    "proxyConfiguration": {"useApifyProxy": True, "apifyProxyGroups": ["RESIDENTIAL"]},
}, "0.05")
sys.stdout.reconfigure(encoding="utf-8")
for post in sorted(rows, key=lambda row: row["likes"] if row.get("likes") is not None else -1, reverse=True):
    print(post.get("url") or post.get("input"), post.get("createdAt", ""))
    print(f"  {count(post, 'likes')} likes, {count(post, 'comments')} comments")
    if not post.get("text"):
        print(" ", post.get("noTranscriptReason") or post.get("error") or "No transcript")
        continue
    if post.get("hook"):
        print(f"  Open {post['hookStartSeconds']}–{post['hookEndSeconds']}s  {post['hook']}")
    else:
        print("  No opening speech before 3s")
    if post.get("hookIsClosingLine"):
        print("  Same segment closes the Reel")
    elif post.get("closingLine"):
        print(f"  Close {post['closingStartSeconds']}–{post['closingEndSeconds']}s  {post['closingLine']}")
    if post.get("reusedFrom"):
        print("  Speech reused from", post["reusedFrom"])
