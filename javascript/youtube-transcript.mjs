// npm install, then set APIFY_TOKEN and run node youtube-transcript.mjs dQw4w9WgXcQ
import { ApifyClient } from 'apify-client';

const videos = process.argv.slice(2);
const token = process.env.APIFY_TOKEN;
if (!token || !videos.length) {
    console.error('Set APIFY_TOKEN and supply video URLs or IDs.');
    process.exit(1);
}

let runId;
try {
    const client = new ApifyClient({ token, maxRetries: 0 });
    const started = await client.actor('pikoulas/youtube-transcripts').start({
        videos, maxVideosPerSource: 1, includeTimestamps: true, speechToText: false,
    }, { maxTotalChargeUsd: 0.05, restartOnError: false });
    if (!/^[a-zA-Z0-9]{17}$/.test(started.id)) throw new Error();
    runId = started.id;
    console.error(`https://console.apify.com/actors/runs/${runId}`);
    const run = await client.run(runId).waitForFinish();
    if (run.id !== runId || !run.defaultDatasetId) throw new Error();
    console.error(run.status, (run.statusMessage ?? '').replaceAll(token, '[redacted]'));
    const { items } = await client.dataset(run.defaultDatasetId).listItems();
    for (const item of items) {
        console.log(item.title ?? item.source ?? item.videoId, item.url ?? '');
        console.log(item.text ?? item.error ?? 'No captions', '\n');
    }
    if (run.status !== 'SUCCEEDED') process.exitCode = 1;
} catch {
    // SDK errors can include the Authorization header.
    console.error(runId
        ? `Could not read run ${runId}. Recover its results in Apify Console before starting again.`
        : 'Start unconfirmed. Check Apify Console before starting another paid run.');
    process.exitCode = 1;
}
