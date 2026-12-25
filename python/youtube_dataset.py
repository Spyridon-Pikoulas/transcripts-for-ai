"""Read one source batch for up to $0.12, or retrieve a run by ID without starting another."""
import argparse
import json
import re
import sys

from _runs import read_rows, run_rows

parser = argparse.ArgumentParser(description=__doc__)
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument("--dataset", help="Source dataset ID for a NEW paid run")
mode.add_argument("--read", help="Existing run ID to read")
parser.add_argument("--offset", type=int, help="Source rows to skip, default 0")
parser.add_argument("--rows", type=int, help="Source rows to scan, default 100, maximum 1000")
args = parser.parse_args()
if not re.fullmatch(r"[a-zA-Z0-9]{17}", args.read or args.dataset or ""):
    parser.error("Use a 17-character ID.")
if args.read:
    if args.rows is not None or args.offset is not None:
        parser.error("--read retrieves the original batch. Omit --rows and --offset.")
    rows = read_rows(args.read)
else:
    limit = args.rows if args.rows is not None else 100
    offset = args.offset or 0
    if not 1 <= limit <= 1000 or offset < 0:
        parser.error("Use --rows 1 to 1000 and a nonnegative --offset.")
    rows = run_rows("youtube-transcripts", {
        "datasetIds": [args.dataset], "datasetOffset": offset, "maxDatasetRows": limit,
        "includeTimestamps": True, "speechToText": False, "reuseDays": 7,
    }, "0.12")

sys.stdout.reconfigure(encoding="utf-8")
for item in rows:
    print(json.dumps(item, ensure_ascii=False))
