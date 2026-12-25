"""Save SRT subtitles for one recorded clip. Limit the run to $0.25."""
import argparse
import urllib.request

from _runs import run_rows

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("url", help="Public recording page or direct file URL")
args = parser.parse_args()
rows = run_rows("video-transcriber", {
    "urls": [args.url], "maxVideosPerUrl": 1, "subtitles": True,
}, "0.25")
for item in rows:
    if not item.get("srtUrl"):
        print(item.get("noTranscriptReason") or item.get("error") or "No SRT file. Check the run's dataset.")
        continue
    try:
        urllib.request.urlretrieve(item["srtUrl"], "transcript-1.srt")
    except Exception:
        raise SystemExit("Download failed. Open the saved run's Files view before starting again.") from None
    print("saved" if item.get("isComplete", True) else "partial", "transcript-1.srt")
