# Convert a recording to text and SRT subtitles

Follow the [setup steps](../README.md#quick-start), then run the
[subtitle script](../python/video_to_srt.py) with a direct audio or video file
or a supported public recording page such as TED. It requests one clip with
a **$0.25 run limit**.

```bash
python python/video_to_srt.py "https://www.ted.com/talks/candace_parker_how_to_break_down_barriers_and_not_accept_limits"
```

The [Video Transcriber](https://apify.com/pikoulas/video-transcriber) uses
Whisper. The script saves `transcript-1.srt` in the current folder. The
dataset row includes `text` and links to available files in `srtUrl` and
`vttUrl`. Check `isComplete` for a partial recording. If a download fails,
use the existing run's dataset to retrieve the file.

## What a run costs

The default 8 GB start costs **$0.004**. Whisper base costs $0.003 per
started audio minute per recording, or **$0.034** including startup for
one ten-minute clip with speech. Whisper small costs $0.010 per started
minute. Optional speaker labels add $0.010 per minute when delivered.
The script uses base without speaker labels.

A silent or unreadable file has no transcription charge. Startup and
residential proxy costs can still apply. Traffic costs $0.0012 per billed
100 KB. The Actor requests at least five units at a time when budget permits.
`maxMinutesPerVideo` can limit transcription but may still require downloading
the full file.

## Which links work?

Use recordings you have permission to process. Private or DRM-protected media,
live streams, X and Vimeo pages are unsupported. For Vimeo use a public direct
file link. Check the Actor for other restrictions. For YouTube videos with
captions, [the YouTube example](../youtube/README.md) costs $0.001 per new
transcript plus startup and any proxy traffic.
