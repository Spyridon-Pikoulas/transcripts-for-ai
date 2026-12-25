"""Shared by the capped examples. Keep stdout available for exported rows."""
import argparse
import json
import os
import re
import sys
from http.client import HTTPSConnection

from apify_client import ApifyClient


def profile(value, limit):
    name = value.removeprefix("@")
    if len(name) > limit or not re.fullmatch(r"[a-zA-Z0-9_]+(?:\.[a-zA-Z0-9_]+)*", name):
        raise argparse.ArgumentTypeError("Supply a username or @handle without a URL.")
    return value


def token():
    value = os.getenv("APIFY_TOKEN")
    if not value:
        raise SystemExit("Set APIFY_TOKEN before running this example.")
    return value


def read_rows(run_id):
    secret = token()
    try:
        client = ApifyClient(secret)
        run = client.run(run_id).wait_for_finish()
        if not run or run.id != run_id or not run.default_dataset_id:
            raise ValueError
        print(run.status, (run.status_message or "").replace(secret, "[redacted]"), file=sys.stderr)
        yield from client.dataset(run.default_dataset_id).iterate_items()
    except Exception:
        raise SystemExit(f"Could not read run {run_id}. Check https://console.apify.com/actors/runs/{run_id} "
                         "before starting again.") from None


def run_rows(actor, inputs, usd):
    # The SDK retries requests. Send the paid POST once, then use the SDK for reads.
    secret = token()
    connection = HTTPSConnection("api.apify.com", timeout=90)
    try:
        path = f"/v2/acts/pikoulas~{actor}/runs?maxTotalChargeUsd={usd}&restartOnError=false"
        connection.request("POST", path, json.dumps(inputs).encode(), {
            "Authorization": f"Bearer {secret}", "Content-Type": "application/json",
        })
        response = connection.getresponse()
        if not 200 <= response.status < 300:
            raise ValueError
        run_id = json.load(response)["data"]["id"]
        if not re.fullmatch(r"[a-zA-Z0-9]{17}", run_id):
            raise ValueError
    except Exception:
        raise SystemExit("Start unconfirmed. Check Apify Console before starting again.") from None
    finally:
        connection.close()
    print(f"Run {run_id}  https://console.apify.com/actors/runs/{run_id}", file=sys.stderr, flush=True)
    return read_rows(run_id)


def count(item, field):
    value = item.get(field)
    return f"{value:,}" if value is not None else "unknown"
