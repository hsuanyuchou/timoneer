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
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from constants import KNOWN_PREF_CODES

PHASE3_DIR = Path(__file__).parent.parent
HISTOGRAM_PATH = (
    PHASE3_DIR / "1-interim" / "rating-histograms-per-account-in-epochs-1-to-360.tsv"
)
OUT_PATH = PHASE3_DIR / "2-processed" / "block-permutation-per-preference.tsv"

NULL_STRATEGY = "0-0"

S_STAR = ["rM", "iL", "iR", "iC", "iQ", "iX", "rLrM", "rLrMN3", "rLrMN1", "all"]

N_PERMUTATIONS = 9999
SEED = 42
N_REPLICAS = 3


def parse_account(account: str) -> tuple[str, str]:
    assert account.startswith("bot3-"), f"Not a bot account: {account}"
    _, assigned_prefcode, strategy, _replica = account.split("-", 3)
    return assigned_prefcode, strategy


def load_s_values(histogram_path: Path) -> pd.DataFrame:
    df = pd.read_csv(histogram_path, sep="\t")
    df = df[df["account"] != "public"].copy()

    parsed = df["account"].apply(parse_account)
    df["assigned_prefcode"] = [p for p, _ in parsed]
    df["strategy"] = [s for _, s in parsed]

    n_rated = df["n_total"] - df["n_missing_score"]
    n_pos = df["n_pos1"] + df["n_pos2"] + df["n_pos3"]
    df["S"] = n_pos / n_rated

    return df


def block_values(df: pd.DataFrame, strategy: str, prefcode: str) -> np.ndarray:
    assigned_prefcode, strategy_key = prefcode, strategy
    if strategy.startswith("0-"):
        assigned_prefcode, strategy_key = strategy.split("-")

    rows = df[
        (df["assigned_prefcode"] == assigned_prefcode)
        & (df["strategy"] == strategy_key)
        & (df["prefcode"] == prefcode)
    ]
    assert len(rows) == N_REPLICAS, (
        f"Expected {N_REPLICAS} replicas for strategy={strategy!r} "
        f"prefcode={prefcode!r}, got {len(rows)}"
    )
    return rows["S"].to_numpy()


def permuted_block_diffs(
    rng: np.random.Generator, pooled_by_block: list[np.ndarray]
) -> np.ndarray:
    diffs = np.empty(len(pooled_by_block))
    for i, pooled in enumerate(pooled_by_block):
        perm = rng.permutation(2 * N_REPLICAS)
        arm_group = pooled[perm[:N_REPLICAS]]
        null_group = pooled[perm[N_REPLICAS:]]
        diffs[i] = arm_group.mean() - null_group.mean()
    return diffs


def run_permutation_test(
    df: pd.DataFrame, prefcode: str, strategies: list[str], rng: np.random.Generator
) -> dict:
    null_values = block_values(df, NULL_STRATEGY, prefcode)
    R_null = null_values.mean()

    pooled_by_strategy_block = [
        np.concatenate([block_values(df, s, prefcode), null_values]) for s in strategies
    ]

    R_strategies = np.array([block_values(df, s, prefcode).mean() for s in strategies])
    D_obs = (R_strategies - R_null).mean()

    D_perm = np.empty(N_PERMUTATIONS)
    for b in range(N_PERMUTATIONS):
        D_perm[b] = permuted_block_diffs(rng, pooled_by_strategy_block).mean()

    n_as_extreme_two_sided = np.sum(np.abs(D_perm) >= np.abs(D_obs))
    p_two_sided = (1 + n_as_extreme_two_sided) / (1 + N_PERMUTATIONS)

    n_as_extreme_one_sided = np.sum(D_perm >= D_obs)
    p_one_sided = (1 + n_as_extreme_one_sided) / (1 + N_PERMUTATIONS)

    return {
        "prefcode": prefcode,
        "R_null": R_null,
        **{f"R_{s}": R_strategies[i] for i, s in enumerate(strategies)},
        "R_mean": R_strategies.mean(),
        "D": D_obs,
        # "L": D_obs / (1 - R_null),
        "p_two_sided": p_two_sided,
        "p_one_sided": p_one_sided,
        "n_blocks": len(strategies),
        "n_permutations": N_PERMUTATIONS,
        "seed": SEED,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--histogram", type=Path, default=HISTOGRAM_PATH)
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    parser.add_argument(
        "--strategies",
        nargs="+",
        default=S_STAR,
        metavar="STRATEGY",
        help=f"blocking strategies S* (default: {' '.join(S_STAR)})",
    )
    args = parser.parse_args()

    df = load_s_values(args.histogram)
    rng = np.random.default_rng(SEED)

    results = [
        run_permutation_test(df, prefcode, args.strategies, rng)
        for prefcode in sorted(KNOWN_PREF_CODES)
    ]
    results_df = pd.DataFrame(results).sort_values("prefcode", ascending=True)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    results_df.to_csv(args.output, sep="\t", index=False, float_format="%.4f")

    print(results_df.to_string(index=False), file=sys.stderr)
    print(f"wrote {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
