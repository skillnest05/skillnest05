"""Leaderboard validation, ranking, and CLI persistence utilities."""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HANDLE_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{2,20}$")
MAX_ENTRIES = 10
MIN_SCORE = 1
MAX_SCORE = 500_000
MIN_COMBO = 1
MAX_COMBO = 50
_MAX_TIMESTAMP_LEN = 64


def validate_and_normalize_handle(raw: str) -> str:
    """Strip an optional single leading '@' and validate a GitHub-style handle."""
    if not isinstance(raw, str):
        raise ValueError("Handle must be a string.")
    candidate = raw.strip()
    if candidate.startswith("@"):
        candidate = candidate[1:]
    if not HANDLE_PATTERN.fullmatch(candidate):
        raise ValueError(
            "Handle must be 2-20 characters of letters, digits, '_' or '-'."
        )
    return candidate


def _validate_iso_timestamp(value: str) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > _MAX_TIMESTAMP_LEN:
        raise ValueError("achieved_at must be a valid ISO-8601 timestamp string.")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid ISO-8601 timestamp: {value!r}") from exc
    if not (2020 <= parsed.year <= 2100):
        raise ValueError("Timestamp year is out of valid range.")
    return value


def apply_score_submission(
    board: dict,
    handle: str,
    score: int,
    max_combo: int,
    achieved_at: str,
) -> dict:
    """Validate and apply a score submission, keeping personal bests and top 10."""
    if not isinstance(board, dict):
        raise ValueError("Leaderboard payload must be a JSON object.")
    raw_entries = board.get("entries", [])
    if not isinstance(raw_entries, list):
        raise ValueError("Leaderboard 'entries' must be a list.")

    normalized_handle = validate_and_normalize_handle(handle)
    if isinstance(score, bool) or not isinstance(score, int) or not (MIN_SCORE <= score <= MAX_SCORE):
        raise ValueError(f"Score must be an integer between {MIN_SCORE} and {MAX_SCORE}.")
    if (
        isinstance(max_combo, bool)
        or not isinstance(max_combo, int)
        or not (MIN_COMBO <= max_combo <= MAX_COMBO)
    ):
        raise ValueError(f"max_combo must be an integer between {MIN_COMBO} and {MAX_COMBO}.")
    timestamp = _validate_iso_timestamp(achieved_at)

    entries = [copy.deepcopy(entry) for entry in raw_entries if isinstance(entry, dict)]
    match_idx = next(
        (
            idx
            for idx, entry in enumerate(entries)
            if str(entry.get("handle", "")).lower() == normalized_handle.lower()
        ),
        None,
    )

    if match_idx is None:
        entries.append(
            {
                "handle": normalized_handle,
                "score": score,
                "maxCombo": max_combo,
                "achievedAt": timestamp,
            }
        )
    else:
        existing = entries[match_idx]
        if score > int(existing.get("score", 0)):
            entries[match_idx] = {
                "handle": normalized_handle,
                "score": score,
                "maxCombo": max_combo,
                "achievedAt": timestamp,
            }

    entries.sort(
        key=lambda entry: (
            -int(entry.get("score", 0)),
            -int(entry.get("maxCombo", 0)),
            str(entry.get("achievedAt", "")),
            str(entry.get("handle", "")).lower(),
        )
    )

    return {
        "updatedAt": timestamp,
        "entries": entries[:MAX_ENTRIES],
    }


def load_leaderboard(path: Path) -> dict:
    """Load the leaderboard JSON payload from disk."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Leaderboard file must contain a JSON object.")
    return data


def save_leaderboard(path: Path, data: dict) -> None:
    """Write the leaderboard JSON payload atomically with UTF-8 formatting."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(
        dir=str(target.parent),
        prefix=f".{target.stem}-",
        suffix=".tmp",
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(serialized)
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Update the skillnest05 leaderboard JSON.")
    parser.add_argument("--handle", required=True, help="Player GitHub handle (leading @ optional).")
    parser.add_argument("--score", required=True, type=int, help="Submitted run score (1-500000).")
    parser.add_argument("--max-combo", required=True, type=int, help="Maximum combo achieved (1-50).")
    parser.add_argument(
        "--submitted-at",
        default=None,
        help="ISO-8601 UTC submission timestamp (defaults to current UTC time).",
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=Path("data/leaderboard.json"),
        help="Path to leaderboard JSON file (default: data/leaderboard.json).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    submitted_at = args.submitted_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    board = load_leaderboard(args.file)
    updated = apply_score_submission(
        board=board,
        handle=args.handle,
        score=args.score,
        max_combo=args.max_combo,
        achieved_at=submitted_at,
    )
    save_leaderboard(args.file, updated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
