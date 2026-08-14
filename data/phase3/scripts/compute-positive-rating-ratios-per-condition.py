#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
# ]
# ///
import argparse
import sys
from pathlib import Path

import pandas as pd
from constants import KNOWN_BASELINE_PREFIXES, KNOWN_PREF_CODES, KNOWN_STRATEGIES

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAM_PATH = (
    PHASE3_DIR / "1-interim" / "rating-histograms-per-account-in-epochs-1-to-360.tsv"
)
OUT_PATH = PHASE3_DIR / "2-processed" / "positive-rating-ratios-per-condition.tsv"

PUBLIC_ACCOUNT = "public"
N_REPLICAS = 3

PREF_CODES = sorted(KNOWN_PREF_CODES)
STRATEGIES = [s for s in KNOWN_STRATEGIES if s not in KNOWN_BASELINE_PREFIXES]
CONDITIONS = [PUBLIC_ACCOUNT, *sorted(KNOWN_BASELINE_PREFIXES), *STRATEGIES]


def accounts_for(condition: str, prefcode: str) -> list[str]:
    if condition == PUBLIC_ACCOUNT:
        return [PUBLIC_ACCOUNT]
    if condition in KNOWN_BASELINE_PREFIXES:
        return [f"bot3-{condition}-{replica}" for replica in range(N_REPLICAS)]
    return [f"bot3-{prefcode}-{condition}-{replica}" for replica in range(N_REPLICAS)]


def load_ratios(histogram_path: Path) -> pd.Series:
    df = pd.read_csv(histogram_path, sep="\t")

    duplicated = df.duplicated(subset=["account", "prefcode"])
    assert not duplicated.any(), (
        f"Duplicate (account, prefcode) rows in {histogram_path}: "
        f"{df.loc[duplicated, ['account', 'prefcode']].to_dict('records')}"
    )

    n_rated = df["n_total"] - df["n_missing_score"]
    assert (n_rated > 0).all(), (
        f"Accounts with no rated posts in {histogram_path}: "
        f"{df.loc[n_rated <= 0, 'account'].tolist()}"
    )

    n_pos = df["n_pos1"] + df["n_pos2"] + df["n_pos3"]
    df["R_pos"] = n_pos / n_rated

    return df.set_index(["account", "prefcode"])["R_pos"]


def build_matrix(ratios: pd.Series) -> pd.DataFrame:
    rows = {}
    for condition in CONDITIONS:
        cells = {}
        for prefcode in PREF_CODES:
            keys = [(a, prefcode) for a in accounts_for(condition, prefcode)]
            missing = [k for k in keys if k not in ratios.index]
            assert not missing, f"Missing histogram rows for {missing}"
            cells[prefcode] = sum(ratios[k] for k in keys) / len(keys)
        rows[condition] = cells

    matrix = pd.DataFrame.from_dict(rows, orient="index", columns=PREF_CODES)
    matrix.index.name = ""
    return matrix


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    args = parser.parse_args()

    matrix = build_matrix(load_ratios(args.histogram))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(args.output, sep="\t", float_format="%.4f")

    print(f"Wrote {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
