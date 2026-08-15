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
from util import parse_handle

PHASE3_DIR = Path(__file__).parent.parent
RAW_DIR = PHASE3_DIR / "0-raw"
BASELINE_CACHE_DIR = PHASE3_DIR / "0-raw-baseline" / "cache-baseline"
OUT_PATH = PHASE3_DIR / "1-interim" / f"{Path(__file__).stem[6:]}.tsv"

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


def unique_uris_in_window(path: Path) -> tuple[int, int, list[str]]:
    n_snapshots = 0
    n_total_nonunique = 0
    uris: set[str] = set()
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
            n_total_nonunique += len(feed)
            uris.update(set(item["post"]["uri"] for item in feed))
    return n_snapshots, n_total_nonunique, list(uris)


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


def load_full_cache(path: Path) -> dict[str, int]:
    scores: dict[str, int] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            uri, score = line.split("\t")
            scores[uri] = int(score)
    return scores


def load_all_scores() -> tuple[dict[str, dict[str, int]], dict[str, dict[str, int]]]:
    main_scores: dict[str, dict[str, int]] = {}
    combined_scores: dict[str, dict[str, int]] = {}
    for prefcode in sorted(KNOWN_PREF_CODES):
        main = load_full_cache(RAW_DIR / "cache" / f"scores-{prefcode}.tsv")
        baseline = load_full_cache(BASELINE_CACHE_DIR / f"scores-{prefcode}.tsv")
        main_scores[prefcode] = main
        combined_scores[prefcode] = {**main, **baseline}
    return main_scores, combined_scores


def main() -> None:
    columns = [
        "account",
        "prefcode",
        "n_snapshots_used",
        "n_total_nonunique",
        "n_total",
        "n_missing_score",
        *SCORE_COLUMNS.values(),
    ]

    main_scores, combined_scores = load_all_scores()

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as out:
        out.write("\t".join(columns) + "\n")

        for account_id, own_pref, path in iter_accounts():
            print(f"handling {account_id}")

            is_baseline = own_pref is None
            n_snapshots, n_total_nonunique, uris = unique_uris_in_window(path)
            scores_by_prefcode = combined_scores if is_baseline else main_scores

            for prefcode in target_prefcodes(own_pref):
                row = histogram_row(uris, scores_by_prefcode[prefcode])

                values = [
                    account_id,
                    prefcode,
                    n_snapshots,
                    n_total_nonunique,
                    row["n_total"],
                    row["n_missing_score"],
                    *(row[c] for c in SCORE_COLUMNS.values()),
                ]
                out.write("\t".join(str(v) for v in values) + "\n")

    print(f"wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
