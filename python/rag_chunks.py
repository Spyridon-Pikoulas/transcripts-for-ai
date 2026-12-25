"""Save caption chunks with timed source links in chunks.jsonl, up to $0.05 per run.

    python rag_chunks.py @lexfridman 10
"""
import json
import sys

from _runs import run_rows

sys.stdout.reconfigure(encoding="utf-8")
channel, count = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10
if count < 1:
    raise SystemExit("Supply a positive video count.")
rows = run_rows("youtube-transcripts", {
    "channels": [channel], "maxVideosPerSource": count, "chunkWords": 200,
    "speechToText": False, "reuseDays": 30,
}, "0.05")
with open("chunks.jsonl", "w", encoding="utf-8") as out:
    for item in rows:
        for c in item.get("chunks") or []:
            out.write(json.dumps({
                "id": f"{item['videoId']}-{c['index']}",
                "text": c["text"],
                "metadata": {"title": item.get("title"), "channel": item.get("channel"), "publishedAt": item.get("publishedAt"),
                             "link": c["link"], "start": c["start"], "end": c["end"]},
            }, ensure_ascii=False) + "\n")
        print(item.get("title"), len(item.get("chunks") or []), "chunks")
