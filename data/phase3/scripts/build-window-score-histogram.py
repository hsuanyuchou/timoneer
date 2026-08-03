#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "seaborn>=0.12",
# ]
# ///
import json
from datetime import datetime
from pathlib import Path

from constants import KNOWN_PREF_CODES, KNOWN_SCORES
from util import load_scores_for_uris, parse_handle

RAW_DIR = Path(__file__).parent.parent / "0-raw"
BASELINE_CACHE_DIR = RAW_DIR.parent / "0-raw-baseline" / "cache-baseline"
OUT_PATH = RAW_DIR.parent / "1-interim" / "epochs_1_to_360-score-histogram.tsv"

WINDOW_START = datetime.fromisoformat("2026-07-03T09:50:00Z")  # epoch 1
WINDOW_END = datetime.fromisoformat("2026-07-18T09:50:00Z")  # epoch 361

SCORE_COLUMNS = {
    -3: "n_neg3",
    -2: "n_neg2",
    -1: "n_neg1",
    0: "n_0",
    1: "n_pos1",
    2: "n_pos2",
    3: "n_pos3",
}


def uris_in_window(path: Path) -> tuple[int, list[str]]:
    n_snapshots = 0
    uris: list[str] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            ts = datetime.fromisoformat(data["timestamp"])
            if not (WINDOW_START <= ts < WINDOW_END):
                continue
            n_snapshots += 1
            feed = data["message"]["hydratedFeed"]["feed"]
            uris.extend(item["post"]["uri"] for item in feed)
    return n_snapshots, uris


def histogram_row(uris: list[str], scores: dict[str, int]) -> dict[str, int]:
    row = {"n_total": 0, "n_missing_score": 0, **{c: 0 for c in SCORE_COLUMNS.values()}}
    for uri in uris:
        row["n_total"] += 1
        score = scores.get(uri)
        if score is None:
            row["n_missing_score"] += 1
            continue
        assert score in KNOWN_SCORES, f"Bad score: {score}"
        row[SCORE_COLUMNS[score]] += 1
    return row


def iter_accounts():
    for path in sorted(RAW_DIR.glob("feeds-*.jsonl")):
        if path.name == "feeds-public.jsonl":
            yield "public", None, path
            continue
        try:
            prefcode, strategy, replica = parse_handle(path.name, "feeds")
        except (AssertionError, ValueError):
            continue  # skip stray non-experiment files
        account_id = f"bot3-{prefcode}-{strategy}-{replica}"
        own_pref = None if prefcode == "0" else prefcode
        yield account_id, own_pref, path


def target_prefcodes(own_pref: str | None) -> list[str]:
    return sorted(KNOWN_PREF_CODES) if own_pref is None else [own_pref]


def load_scores_with_baseline_overlay(
    prefcode: str, seen_uris: set[str], is_baseline: bool
) -> dict[str, int]:
    scores = load_scores_for_uris(
        RAW_DIR / "cache" / f"scores-{prefcode}.tsv", seen_uris
    )
    if is_baseline:
        scores.update(
            load_scores_for_uris(
                BASELINE_CACHE_DIR / f"scores-{prefcode}.tsv", seen_uris
            )
        )
    return scores


if __name__ == "__main__":
    columns = [
        "account",
        "prefcode",
        "n_snapshots_used",
        "n_total",
        "n_missing_score",
        *SCORE_COLUMNS.values(),
    ]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as out:
        out.write("\t".join(columns) + "\n")

        for account_id, own_pref, path in iter_accounts():
            is_baseline = own_pref is None
            n_snapshots, uris = uris_in_window(path)
            seen_uris = set(uris)

            for prefcode in target_prefcodes(own_pref):
                scores = load_scores_with_baseline_overlay(
                    prefcode, seen_uris, is_baseline
                )
                row = histogram_row(uris, scores)

                values = [
                    account_id,
                    prefcode,
                    n_snapshots,
                    row["n_total"],
                    row["n_missing_score"],
                    *(row[c] for c in SCORE_COLUMNS.values()),
                ]
                out.write("\t".join(str(v) for v in values) + "\n")

    print(f"wrote {OUT_PATH}")
