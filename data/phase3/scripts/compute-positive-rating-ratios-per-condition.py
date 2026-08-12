#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "numpy>=1.24",
#   "seaborn>=0.12",
# ]
# ///
import argparse
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from constants import KNOWN_BASELINE_PREFIXES, KNOWN_PREF_CODES, KNOWN_STRATEGIES

PHASE3_DIR = Path(__file__).parent.parent
PROCESSED_DIR = PHASE3_DIR / "2-processed"
PER_ACCOUNT_PATH = PROCESSED_DIR / "positive-rating-ratios-per-account.tsv"
OUT_PATH = PROCESSED_DIR / "positive-rating-ratios-per-condition.tsv"
SEM_OUT_PATH = PROCESSED_DIR / "positive-rating-ratio-sems-per-condition.tsv"

PUBLIC_ACCOUNT = "public"
N_REPLICAS = 3

# Resolution of a single R_a: one post flipping in a ~10k-post feed history.
ACCOUNT_DECIMALS = 4
MIN_DECIMALS = 1

PREF_CODES = sorted(KNOWN_PREF_CODES)
STRATEGIES = [s for s in KNOWN_STRATEGIES if s not in KNOWN_BASELINE_PREFIXES]
CONDITIONS = [PUBLIC_ACCOUNT, *sorted(KNOWN_BASELINE_PREFIXES), *STRATEGIES]


def condition_of(row_label: str) -> str:
    if row_label == PUBLIC_ACCOUNT:
        return PUBLIC_ACCOUNT
    condition, _, _replica = row_label.rpartition("-")
    return condition


def load_per_account(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t", index_col=0)

    missing = [p for p in PREF_CODES if p not in df.columns]
    assert not missing, f"Missing preference columns in {path}: {missing}"
    assert not df[PREF_CODES].isna().any().any(), f"Holes in {path}"

    return df[PREF_CODES]


def aggregate(per_account: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    conditions = per_account.index.map(condition_of)

    unknown = sorted(set(conditions) - set(CONDITIONS))
    assert not unknown, f"Unknown conditions: {unknown}"

    grouped = per_account.groupby(conditions, sort=False)

    counts = grouped.size()
    expected = {PUBLIC_ACCOUNT: 1}
    for condition, n in counts.items():
        n_expected = expected.get(condition, N_REPLICAS)
        assert (
            n == n_expected
        ), f"Expected {n_expected} replicas for condition {condition!r}, got {n}"

    mean = grouped.mean().reindex(CONDITIONS)
    # ddof=1 leaves NaN for the single-account public row, which has no spread.
    sd = grouped.std(ddof=1).reindex(CONDITIONS)
    sem = sd.div(np.sqrt(counts.reindex(CONDITIONS)), axis=0)

    mean.index.name = ""
    sem.index.name = ""
    return mean, sem


def decimals_for(sem: float) -> int:
    if not np.isfinite(sem) or sem <= 0:
        return ACCOUNT_DECIMALS
    return max(MIN_DECIMALS, min(ACCOUNT_DECIMALS, -math.floor(math.log10(sem))))


def format_matrix(
    values: pd.DataFrame, sem: pd.DataFrame, decimals: int | None
) -> pd.DataFrame:
    formatted = values.copy().astype(object)
    for condition in values.index:
        for prefcode in values.columns:
            value = values.at[condition, prefcode]
            if not np.isfinite(value):
                formatted.at[condition, prefcode] = ""
                continue
            n_decimals = (
                decimals
                if decimals is not None
                else decimals_for(sem.at[condition, prefcode])
            )
            formatted.at[condition, prefcode] = f"{value:.{n_decimals}f}"
    return formatted


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--per-account", type=Path, default=PER_ACCOUNT_PATH)
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    parser.add_argument("--sem-output", type=Path, default=SEM_OUT_PATH)
    parser.add_argument(
        "--decimals",
        type=int,
        default=None,
        metavar="N",
        help="force fixed precision instead of one digit per cell's SEM",
    )
    args = parser.parse_args()

    mean, sem = aggregate(load_per_account(args.per_account))

    mean_out = format_matrix(mean, sem, args.decimals)
    sem_out = format_matrix(sem, sem, args.decimals or ACCOUNT_DECIMALS)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    mean_out.to_csv(args.output, sep="\t")
    args.sem_output.parent.mkdir(parents=True, exist_ok=True)
    sem_out.to_csv(args.sem_output, sep="\t")

    print(mean_out.to_string(), file=sys.stderr)
    print(f"wrote {args.output}", file=sys.stderr)
    print(f"wrote {args.sem_output}", file=sys.stderr)


if __name__ == "__main__":
    main()
