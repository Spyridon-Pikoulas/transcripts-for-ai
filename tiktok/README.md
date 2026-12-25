# Compare TikTok opening lines with views and shares

After [setup](../README.md#quick-start), run the
[profile example](../python/tiktok_profile.py) from the repository root.

```bash
python python/tiktok_profile.py nasa 5
```

The [TikTok Transcript Scraper](https://apify.com/pikoulas/tiktok-transcripts)
checks up to five posts. The script sorts the results by views, then shows
likes, shares, the timed hook and a transcript preview. Compare posts of
similar age. The counts are snapshots and cannot establish why a video did
well. Missing counts appear as unknown. Visible zeros stay zero.

## Read the hook

`hook` joins **all caption segments starting before 5.00 seconds**. A line
that starts at 4.8 and ends at 6.2 seconds appears in full. The script
requests `includeTimestamps` and prints the first included `start` and last
included `end` from `segments`. A blank hook can mean speech starts later.
For posts without text, check `noTranscriptReason`. The Actor selects one
available track. `languages` sets preferences.

To compare a scraper's dataset instead, use **Videos from datasets** with
`maxDatasetRows` set to 10, clear the example video and keep profiles empty.
Open **Hooks** and sort by views. Skips and duplicates count toward the cap.
Join output back by `id` or `url`. Use a dataset of video posts only because
a long numeric string can be interpreted as a video ID.

## Cost and repeats

The script caps the run at **$0.05** with speech fallback off. Five caption
transcripts cost **$0.0055** including the 256 MB start. Add $0.0012 per billed
100 KB of residential proxy traffic. The spending limit can shorten a run.

- Repeating the profile or enlarging a dataset sample can charge for captions
  again. Each dataset run starts at the beginning. Use a separate dataset of
  remaining posts to avoid repeating the sample.
- For scheduled profile checks, `onlyNewVideos` uses shared profile history in
  your account. Set `maxVideosPerProfile` above expected activity. Posts beyond
  the limit can be missed. Quiet runs still incur startup and any proxy use.
- Optional `speechToText` can transcribe a playable video without supported
  captions. Whisper base costs $0.003 per started audio minute per video and
  the default 4 GB start costs $0.002. `reuseTranscripts` covers matching
  **speech** transcripts for 30 days. Caption reruns still cost $0.001 each.
  `includeSrt` and `includeVtt` return inline subtitle strings.
