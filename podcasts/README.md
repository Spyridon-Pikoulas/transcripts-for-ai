# Transcribe a podcast or check for new episodes

Follow the [setup steps](../README.md#quick-start). This example runs the
[Podcast Transcription Actor](https://apify.com/pikoulas/podcast-transcripts)
with a show name, Apple Podcasts show URL or RSS feed. Each run has a **$0.50
spending limit**.

```bash
python python/podcast_new_episodes.py "The Daily"
```

The [script](../python/podcast_new_episodes.py) checks one show and saves up
to one transcript as a text file. It uses `onlyNewEpisodes` and your Apify
account's history. A quiet run still incurs startup and any proxy use. A
one-episode limit can miss episodes when several arrive between checks.

The Actor may use a timed publisher transcript where available. Otherwise,
it can run Whisper on accessible audio. Check `transcriptSource` to see which
was used and `isComplete` before treating a file as the full episode. A
spending cutoff can leave partial work. Use the run ID to check Apify
Console before starting again.

## What a run costs

| Charge | Before 24 Dec 2026, 21:35:40.911 UTC | Scheduled from that time |
|---|---:|---:|
| Default 8 GB start, including quiet checks | $0.0004 | $0.004 |
| Delivered publisher transcript | No separate fee | $0.005 per episode |
| Whisper base per started minute | $0.003 | $0.003 |
| Whisper small per started minute | $0.008 | $0.010 |

An hour of Whisper base costs **$0.1804** before the change or **$0.184**
after it, including startup at 8 GB. Optional speaker labels add $0.010 per
Whisper minute. Audio with no detected speech has no Whisper charge.
Residential traffic, when used, adds $0.0012 per billed 100 KB to any run.
The example leaves speaker labels off.

See also [YouTube](../youtube/README.md), [TikTok](../tiktok/README.md),
[Instagram Reels](../instagram/README.md) and [recorded media](../video-to-text/README.md).
