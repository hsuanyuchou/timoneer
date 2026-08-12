#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#   "pandas>=2.0",
#   "seaborn>=0.12",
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
OUT_PATH = PHASE3_DIR / "2-processed" / "positive-rating-ratios-per-account.tsv"

PUBLIC_ACCOUNT = "public"
N_REPLICAS = 3
N_DECIMALS = 4

PREF_CODES = sorted(KNOWN_PREF_CODES)
STRATEGIES = [s for s in KNOWN_STRATEGIES if s not in KNOWN_BASELINE_PREFIXES]


def row_labels() -> list[str]:
    labels = [PUBLIC_ACCOUNT]
    for prefix in sorted(KNOWN_BASELINE_PREFIXES):
        labels += [f"{prefix}-{replica}" for replica in range(N_REPLICAS)]
    for strategy in STRATEGIES:
        labels += [f"{strategy}-{replica}" for replica in range(N_REPLICAS)]
    return labels


def account_for(row_label: str, prefcode: str) -> str:
    if row_label == PUBLIC_ACCOUNT:
        return PUBLIC_ACCOUNT
    strategy, _, replica = row_label.rpartition("-")
    if strategy in KNOWN_BASELINE_PREFIXES:
        return f"bot3-{strategy}-{replica}"
    return f"bot3-{prefcode}-{strategy}-{replica}"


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
    for label in row_labels():
        cells = {}
        for prefcode in PREF_CODES:
            key = (account_for(label, prefcode), prefcode)
            assert key in ratios.index, f"Missing histogram row for {key}"
            cells[prefcode] = ratios[key]
        rows[label] = cells

    matrix = pd.DataFrame.from_dict(rows, orient="index", columns=PREF_CODES)
    matrix.index.name = ""
    return matrix


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    args = parser.parse_args()

    matrix = build_matrix(load_ratios(args.histogram))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    matrix.to_csv(args.output, sep="\t", float_format=f"%.{N_DECIMALS}f")

    print(matrix.to_string(float_format=f"%.{N_DECIMALS}f"), file=sys.stderr)
    print(f"wrote {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
