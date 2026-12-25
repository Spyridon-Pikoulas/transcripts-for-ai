# Transcripts for AI

Get YouTube captions in batches, compare TikTok and Instagram openings, or turn a
recording into timed text. These scripts run paid [Apify](https://apify.com) Actors
on your account. No separate transcription service key is needed.

Using n8n? [Track YouTube mentions in Google Sheets](n8n/README.md) with
timestamped quotes and links from the channels you choose.

## Quick start

From the repository root, install the Python SDK and set `APIFY_TOKEN` to a
[private API token](https://console.apify.com/settings/integrations) in your environment.

```bash
python -m pip install -r python/requirements.txt
python python/youtube_transcript.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

This example requests captions with a **$0.05 run limit**. One new caption
transcript costs $0.00105 including the default start, before any proxy use.
The four examples below print the run ID and Console link to stderr. If a connection
drops, check the existing run before starting again.

| Goal | Example | Limit per run |
|---|---|---:|
| [YouTube video or Short](youtube/README.md) | [Print captions](python/youtube_transcript.py) | $0.05 |
| [YouTube dataset batches](youtube/README.md#process-a-completed-dataset) | [Scan up to 1,000 rows and export results as JSON Lines](python/youtube_dataset.py) | $0.12 |
| [Compare TikTok openings](tiktok/README.md) | [Five posts ranked by views](python/tiktok_profile.py) | $0.05 |
| [Compare Reel openings and endings](instagram/README.md) | [Five Reels ranked by visible likes](python/instagram_hooks.py) | $0.05 |

These are separate runs with separate limits. The limits include startup and
proxy charges. A run can finish with only part of the requested output.

## Which Actor fits?

| Actor | Public inputs and output | Default start | Result charges |
|---|---|---:|---|
| [YouTube](https://apify.com/pikoulas/youtube-transcripts) | Videos, Shorts, channels, searches, playlists and datasets. Caption lines use `start` and `duration` in seconds. | $0.00005 | $0.001 per caption transcript |
| [TikTok](https://apify.com/pikoulas/tiktok-transcripts) | Videos, profiles, hashtags, searches and datasets. Caption lines use `start` and `end`. | $0.0005 | $0.001 per caption transcript |
| [Instagram](https://apify.com/pikoulas/instagram-transcripts) | Reels, video posts, profiles and datasets. Whisper speech segments use `start` and `end`. | $0.002 | $0.003 per started audio minute with base |
| [Podcasts](https://apify.com/pikoulas/podcast-transcripts) | Apple Podcasts, RSS, audio links and datasets. A timed publisher transcript may be available. | $0.0004 before the change below | Whisper base $0.003 per started minute. No separate publisher fee before the change. |
| [Video Transcriber](https://apify.com/pikoulas/video-transcriber) | Supported recording pages, public media files and datasets. No live streams. | $0.004 | $0.003 per started audio minute with base |

- YouTube and TikTok can try Whisper when caption tracks are missing. With
  speech enabled, the default start rises to $0.0002 and $0.002 respectively.
  Whisper base costs $0.003 per started minute of each recording. Optional
  speaker labels on podcasts and recorded media add $0.010 per Whisper minute.
- Podcast pricing is scheduled to change on **24 December 2026 at 21:35:40.911 UTC**.
  The default start becomes $0.004 and publisher transcripts cost $0.005 each.
- Residential traffic can add $0.0012 per billed 100 KB unit. Startup and proxy
  fees can apply even without results. Check the Actor for options, restrictions
  and current rates. Use public material you have permission to process.

## More workflows

- [YouTube from Node.js](javascript/youtube-transcript.mjs) or
  [youtube-transcript-cloud](https://github.com/Spyridon-Pikoulas/youtube-transcript-cloud)
  for a Python client, CLI and local MCP tools.
- [Transcribe podcast episodes](podcasts/README.md) or
  [create subtitles from supported recordings](video-to-text/README.md).
- [Read public articles and news](news/README.md) with source links.
- [Export YouTube chunks for retrieval](python/rag_chunks.py) or
  [save a channel as Markdown](python/youtube_channel_to_markdown.py).
  `chunkWords` groups timed text into approximate word counts. Check the
  source link and time in each chunk before using it as a citation.
  Both channel scripts use captions only and cap a run at $0.05.

## Use them from AI agents (MCP)

Claude, ChatGPT, Cursor and other MCP clients can call all five as tools through
[Apify's MCP server](https://mcp.apify.com):

```json
{
  "mcpServers": {
    "transcripts": {
      "url": "https://mcp.apify.com?tools=pikoulas/youtube-transcripts,pikoulas/tiktok-transcripts,pikoulas/instagram-transcripts,pikoulas/podcast-transcripts,pikoulas/video-transcriber",
      "headers": {"Authorization": "Bearer YOUR_APIFY_TOKEN"}
    }
  }
}
```

Then ask in plain words: "Get the transcripts of the last 5 videos on @lexfridman and list the
guests' main claims."

Or locally, one tool per source (a video, reel or episode at a time), with
[youtube-transcript-cloud](https://github.com/Spyridon-Pikoulas/youtube-transcript-cloud):

```json
{
  "mcpServers": {
    "transcripts": {
      "command": "uvx",
      "args": ["youtube-transcript-cloud", "mcp"],
      "env": {"APIFY_TOKEN": "YOUR_APIFY_TOKEN"}
    }
  }
}
```

The example script limits above do not carry over to MCP calls.
Check the requested sources and run limits before approving a paid call.

## License

The examples are MIT licensed. The Actors are paid per result on Apify; see each one's page for
its pricing.
