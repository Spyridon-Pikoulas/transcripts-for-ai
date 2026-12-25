# Track YouTube mentions in Google Sheets

Open [youtube-mentions.json](youtube-mentions.json), download the raw file and
import it in n8n. The workflow starts inactive. It checks your chosen channels
using [YouTube Transcripts](https://apify.com/pikoulas/youtube-transcripts)
0.1.58. A match includes the words on either side and a link to listen.
No AI account or community nodes are needed. Import tested with n8n 2.49.9.

## Set up once

1. Create a spreadsheet with two tabs. Paste the corresponding tab-separated
   headers into A1. Keep the headers and key columns intact.

**Runs**

```text
runId	state	checkedAt	transcripts	matches	errors	note	console
```

**Mentions**

```text
key	channel	title	keyword	start	end	before	quote	after	link	videoId	runId
```

2. Select your Google Sheets OAuth2 credential on **Read headers**, **Save run ID**,
   **Save mentions** and **Save outcome**. It needs edit access. On **Start once**,
   **Read run** and **Read results** select a Header Auth credential with name
   `Authorization` and value `Bearer YOUR_APIFY_TOKEN`. Use a [private Apify token](https://console.apify.com/settings/integrations)
   that can start the Actor and read its runs and datasets. Keep secrets in credentials.
3. Edit the values at the top of **Settings**. Use the spreadsheet ID between
   `/d/` and `/edit` in its URL. For example, set these values for a paid test.

```js
const mode = 'watch';
const sheetId = 'PASTE_YOUR_SPREADSHEET_ID';
const recoverRunId = '';
const channels = ['@mkbhd', '@veritasium'];
const keywords = ['battery life', 'solar'];
const memory = 'tech-watch-01';
const depth = 3;
const maxUsd = 0.02;
```

4. Execute the whole workflow manually. Inspect **Runs** before activating
   the daily schedule (09:00 UTC). Run one execution at a time per sheet and
   memory. Each watch execution starts a new paid run. Avoid automatic
   workflow retries and use recovery below if a step fails.

## Cost and coverage

At 256 MB each run costs $0.00005 plus $0.0001 per successful channel check
($0.00015 on Free) and $0.001 per new caption transcript, even with no matches.
With two successful checks and six new transcripts, that's **$0.00625 paid**
or **$0.00635 Free**. A quiet check costs $0.00025 or $0.00035 respectively.
Automatic residential proxy use can add $0.0012 per started 100 KiB.
`maxUsd` caps each Apify run separately ($0.001–$1, up to five decimal places).
Near the cap, the Actor checks one video at a time. Channel checks and traffic
can still cost money without a transcript. If Apify reports success with a spending
or time cutoff, **Runs** marks the check `incomplete` and **Mentions** keeps matches from delivered rows.

- Use 1–10 distinct ASCII @handles. Depth is the number of recent uploads checked
  per channel, including Shorts (1–10, up to 25 combined). The first run checks
  this window. Later checks skip remembered videos. Uploads outside it can be missed.
- Use a unique memory per watchlist. Changing keywords does not rescan remembered
  videos. A fresh name can redeliver older uploads. Matching seven-day cache hits
  skip the transcript fee. Missing captions may appear later. Speech fallback is off.
- Use 1–20 literal phrases up to 120 characters each. Matching ignores case
  and can span nearby caption lines. Each phrase counts once per starting timestamp.
  Two phrases at the same time keep separate rows. Times are segment boundaries
  in seconds. More than 100 matches per video marks the run incomplete.

## Recover without another paid start

**Runs** records the ID before up to three 60-second checks. `quiet` means no
new transcripts. `no matches` means transcripts arrived without a hit.
For incomplete checks, inspect the note and Console link, including any
recovery files. A refused or missing video can leave a gap.

If the run is pending or a write fails, pause the schedule. Copy the run ID
from **Runs**, the **Receipt** node or Apify Console. Set `mode = 'recover'`
and `recoverRunId` to that ID, then execute the whole workflow. This only reads
Apify and updates Sheets. Replays match rows by video, exact start time and
phrase. They update the existing evidence and run link. If the ID is unknown,
check Console before starting again. Recovery cannot finish an interrupted scan.

Clear `recoverRunId` and restore `mode = 'watch'` before reactivating.
Use public material you have permission to process and restrict access to
the sheet and n8n execution history.
