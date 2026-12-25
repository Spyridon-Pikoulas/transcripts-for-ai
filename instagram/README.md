# Compare Instagram Reel openings and endings

After [setup](../README.md#quick-start), compare five public videos from one
creator with the [Reel comparison script](../python/instagram_hooks.py).

```bash
python python/instagram_hooks.py hubermanlab 5
```

The [Instagram Transcript Actor](https://apify.com/pikoulas/instagram-transcripts)
transcribes speech. `caption` holds the creator's post copy, while `text` holds
recognized speech. Pinned posts can appear before newer videos. Compare Reels
of similar age and length. For example, read the closing questions alongside
comment counts. Counts alone cannot explain a response.

## Read the comparison

The script ranks by visible likes. In Console, open **Openings and endings**.

- `hook` is the first recognized speech segment starting before 3.00 seconds.
  `hookStartSeconds` and `hookEndSeconds` cover that whole segment. A late
  start leaves the opening blank.
- `closingLine` is the last recognized speech segment. It can end well before
  the video does. See `closingStartSeconds` and `closingEndSeconds`.
  `hookIsClosingLine` is true if the same segment serves both roles.
- Times are approximate. Enable `includeTimestamps` for all segments with
  `start`, `end` and `text`. `translateToEnglish` applies to both lines and
  the transcript. `language` describes the spoken language and
  `outputLanguage` the requested output. Check `noTranscriptReason` for silence.
- Hidden or unavailable engagement appears as unknown, while a visible zero
  stays zero. Instagram often omits `plays` and `views`. These are separate.
  Use one profile per run. Multiple profile scans suppress counts, as do
  direct, dataset and retry rows alongside an active profile scan.

## Cost and repeats

The script caps each run at **$0.05**. At the default 4 GB, five 45-second
Reels with speech cost $0.002 to start plus $0.015 for Whisper base, or
**$0.017** before residential traffic, which the script uses because Instagram
refuses most profile listings without it. Each video's audio rounds up separately.
61 seconds uses two minutes at $0.003 each. Residential traffic costs $0.0012
per billed 100 KB. A run can stop before all five Reels are ready.

The script enables `reuseTranscripts`. A match on Reel, model, language setting
and translation can reuse the speech for 30 days. Look for `reusedFrom` and
`billedMinutes: 0`. Public counts come from the current check. To compare the
same posts over time, use their URLs in `reels` without `profiles`. For a
schedule that prioritizes new posts, use `onlyNewReels` with a profile instead.
Startup and any proxy use still apply.
