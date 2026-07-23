import json
from pathlib import Path


def parse_handle(name: str, log_type: str) -> tuple[str, str, str]:
    prefix = f"{log_type}-bot3-"
    assert name.startswith(prefix), f"Bad name: {name}"
    assert name.endswith(".jsonl"), f"Bad name: {name}"
    handle = name[len(log_type) + 1 : -6]
    handle_prefix = handle.split(".")[0]
    _, prefcode, strategy, replica = handle_prefix.split("-")

    return prefcode, strategy, replica


def parse_feeds_by_epoch(path: Path) -> dict[int, list[str]]:
    uris_by_epoch: dict[int, list[str]] = {}
    with path.open("r", encoding="utf-8") as f:
        for epoch, line in enumerate(f):
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            feed = data["message"]["hydratedFeed"]["feed"]
            uris_by_epoch[epoch] = [item["post"]["uri"] for item in feed]
    return uris_by_epoch


def load_scores_for_uris(cache_path: Path, uris: set[str]) -> dict[str, int]:
    scores: dict[str, int] = {}
    with cache_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            uri, score = line.split("\t")
            if uri in uris:
                scores[uri] = int(score)
    return scores


def load_sampled_uris_by_prefcode(path: Path) -> dict[str, set[str]]:
    uris_by_prefcode: dict[str, set[str]] = {}
    with path.open("r", encoding="utf-8") as f:
        next(f)  # header: uri, preference, group
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            uri, prefcode, _group = line.split("\t")
            uris_by_prefcode.setdefault(prefcode, set()).add(uri)
    return uris_by_prefcode


def load_human_annotation_scores(
    path: Path, prefcode: str | None = None
) -> dict[tuple[str, str], int]:
    scores: dict[tuple[str, str], int] = {}
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            if prefcode is not None and data["preference"] != prefcode:
                continue
            score = data["score"]
            assert (score is not None) or data.get("unavailable")
            if score is None:
                continue
            scores[(data["uri"], data["preference"])] = score
    return scores
