# YouTube captions from videos and datasets

Follow the [setup steps](../README.md#quick-start) and run these commands from
the repository root. They use the [YouTube Transcript Scraper](https://apify.com/pikoulas/youtube-transcripts)
through the Apify SDK. Each new run is paid.

For a daily watchlist, [import the n8n workflow](../n8n/README.md) to save
phrase matches, surrounding words and play links in Google Sheets.

## Process a completed dataset

Replace the sample ID in both commands with the completed scraper run’s
`defaultDatasetId`. Your account needs read access to that dataset.
The [batch script](../python/youtube_dataset.py) asks for caption text and
timestamps with speech fallback off. It caps **each new run at $0.12**.

```bash
python python/youtube_dataset.py --dataset AbCdEfGhIjKlMnOpQ --rows 100 > batch-1.jsonl
```

Save the run ID printed to stderr. Check the status message and JSON Lines
file before moving on. For the next 100 rows of the same stable dataset, use
a zero-based offset of 100.

```bash
python python/youtube_dataset.py --dataset AbCdEfGhIjKlMnOpQ --offset 100 --rows 100 > batch-2.jsonl
```

- `maxDatasetRows` counts **1–1,000 source rows** after `datasetOffset`.
  Even if the first 100 rows contain 10 comments and 10 duplicates, the
  second batch still starts at row 101. The Actor accepts up to ten datasets
  without an offset. This script uses one at a time.
- Use video rows with a YouTube link in `url` or `videoUrl`, or an 11-character
  `videoId`. A bare `id`, a conflicting link, a playlist or a comment can be
  skipped without an output row. Match results by `videoId`, irrespective of order.
- Compare the run’s scanned rows and unique video count with delivered
  transcripts. Look for `error` on unavailable videos and `source` on import
  errors. A spending cutoff or timeout can leave some videos without rows
  even after a complete scan or a successful run status.

### Retrieve a batch without starting another run

If the script disconnects, replace the example below with the **run ID**.
This waits for that run and reads its entire output again, including earlier
rows. Use a fresh file and merge by video ID.

```bash
python python/youtube_dataset.py --read abc123def456ghi78 > recovered.jsonl
```

If the start was unconfirmed, check [Apify Console](https://console.apify.com)
before trying again. Check status and any recovery records for paid work.
For an incomplete batch, submit missing videos or split the same range into
smaller batches. For example, retry rows 101–200 with offsets 100 and 150
and `--rows 50` each time. Each start costs money. The script sets `reuseDays` to 7.
A matching video, language selection and caption type can return `cached: true`
without another transcript charge. Cache misses and repeats after expiry can
be billed again. `onlyNew` does not track dataset inputs.

At the default 256 MB, 80 new captions from 100 scanned rows cost **$0.08005**
including startup. Three residential units add $0.0036. The $0.12 cap may
stop larger batches well before 1,000 transcripts.

## Single videos and collections

```bash
python python/youtube_transcript.py dQw4w9WgXcQ
```

The [plain-text example](../python/youtube_transcript.py) and
[Node.js version](../javascript/youtube-transcript.mjs) each cap a run at $0.05.
A YouTube caption segment has `start`, `duration` and `text`. Add the two times
to get its end in seconds. The Actor's `subtitleFormats` option returns inline
`srt` and `vtt` strings.

For a channel, playlist or search, set `maxVideosPerSource` per source.
With `onlyNew` enabled, a source check costs $0.0001 on paid plans or
$0.00015 on Free, even on a quiet run. Optional `speechToText` can attempt
missing captions with Whisper base at $0.003 per started minute per video.
It raises default startup to $0.0002 and audio downloads can use residential
traffic at $0.0012 per billed 100 KB. The batch example leaves speech off.
