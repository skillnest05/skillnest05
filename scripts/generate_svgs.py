"""Profile SVG generator and README cache-buster."""

from __future__ import annotations

import argparse
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from scripts.github_client import fetch_contribution_bars, fetch_project_stats
from scripts.svg_builders import (
    COMMIT_BRIGHT,
    ICE,
    SIGNAL,
    build_arcade_cabinet_svg,
    build_commit_horizon_svg,
    build_footer_pill_svg,
    build_hero_banner_svg,
    build_stage_card_svg,
    build_stage_live_svg,
)

DEFAULT_ARCADE_URL = "https://skillnest-arcade.vercel.app"
DEFAULT_BARS = [0] * 32


def update_readme_cache_bust(
    readme_text: str,
    asset_names: list[str],
    version_ts: int,
) -> str:
    """Rewrite ?v=<ts> cache-bust params for only the given SVG asset filenames."""
    updated = readme_text
    for name in asset_names:
        pattern = re.compile(
            r"((?:\./)?assets/"
            + re.escape(name)
            + r")(?:\?v=[^\"'\s)>]*)?(?=[\"'\s)>]|$)"
        )
        updated = pattern.sub(rf"\1?v={int(version_ts)}", updated)
    return updated


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_text_utf8(path: Path, content: str) -> None:
    import tempfile

    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent),
        prefix=f".{path.stem}-",
        suffix=".tmp",
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(tmp_path, path)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def _resolve_arcade_url(arcade_url: str | None, projects_data: dict | None) -> str:
    for candidate in (
        arcade_url,
        os.environ.get("ARCADE_URL"),
        projects_data.get("arcadeUrl") if isinstance(projects_data, dict) else None,
    ):
        if isinstance(candidate, str) and candidate.strip():
            stripped = candidate.strip()
            if stripped.startswith(("https://", "http://localhost")):
                return stripped
    return DEFAULT_ARCADE_URL


def generate_all(
    root: Path,
    mode: str = "all",
    offline: bool = False,
    ts: int | None = None,
    arcade_url: str | None = None,
) -> list[Path]:
    """Generate all or leaderboard-only SVGs and cache-bust README.md."""
    if mode not in {"all", "leaderboard"}:
        raise ValueError(f"Unsupported mode {mode!r}; expected 'all' or 'leaderboard'.")

    root_dir = Path(root)
    assets_dir = root_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    version_ts = int(ts) if ts is not None else int(time.time())

    projects_path = root_dir / "data" / "projects.json"
    projects_data = _read_json(projects_path) if projects_path.exists() else {}
    leaderboard_data = _read_json(root_dir / "data" / "leaderboard.json")
    resolved_arcade_url = _resolve_arcade_url(arcade_url, projects_data)

    written_paths: list[Path] = []

    if mode == "leaderboard":
        cabinet_path = assets_dir / "arcade-cabinet.svg"
        _write_text_utf8(
            cabinet_path,
            build_arcade_cabinet_svg(leaderboard_data, resolved_arcade_url),
        )
        written_paths.append(cabinet_path)
    else:
        owner = str(projects_data.get("owner") or "skillnest05").strip()
        projects = list(projects_data.get("projects", []))

        cache_path = root_dir / "data" / "contributions_cache.json"
        cache_data = _read_json(cache_path) if cache_path.exists() else {}
        cached_bars = list(cache_data.get("bars") or DEFAULT_BARS)

        stats_by_id: dict[str, dict | None] = {}
        bars = cached_bars

        if not offline:
            token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or None
            for project in projects:
                pid = str(project.get("id", ""))
                repo = str(project.get("repo", ""))
                stats_by_id[pid] = fetch_project_stats(owner, repo, token) if repo else None

            live_bars = fetch_contribution_bars(owner, token, count=32)
            if live_bars is not None:
                bars = live_bars
                sync_iso = datetime.fromtimestamp(version_ts, tz=timezone.utc).strftime(
                    "%Y-%m-%dT%H:%M:%SZ"
                )
                _write_text_utf8(
                    cache_path,
                    json.dumps({"updatedAt": sync_iso, "bars": bars}, indent=2) + "\n",
                )

        svg_outputs: list[tuple[str, str]] = [
            (
                "hero-banner.svg",
                build_hero_banner_svg(
                    owner=owner,
                    project_count=len(projects),
                    arcade_url=resolved_arcade_url,
                ),
            )
        ]

        for project in projects:
            pid = str(project.get("id", "")).strip()
            svg_outputs.append(
                (
                    f"stage-{pid}.svg",
                    build_stage_card_svg(project, stats_by_id.get(pid), owner),
                )
            )
            svg_outputs.append(
                (
                    f"stage-{pid}-live.svg",
                    build_stage_live_svg(project),
                )
            )

        svg_outputs.extend(
            [
                (
                    "commit-horizon.svg",
                    build_commit_horizon_svg(bars, owner, resolved_arcade_url),
                ),
                (
                    "arcade-cabinet.svg",
                    build_arcade_cabinet_svg(leaderboard_data, resolved_arcade_url),
                ),
                (
                    "footer-portfolio.svg",
                    build_footer_pill_svg(
                        "portfolio",
                        "PORTFOLIO · VERCEL",
                        "skillnest-beige.vercel.app ↗",
                        COMMIT_BRIGHT,
                    ),
                ),
                (
                    "footer-linkedin.svg",
                    build_footer_pill_svg(
                        "linkedin",
                        "LINKEDIN · CONNECT",
                        "in/dheeraj-tolani ↗",
                        ICE,
                    ),
                ),
                (
                    "footer-email.svg",
                    build_footer_pill_svg(
                        "email",
                        "DIRECT · COLLAB",
                        "skillnest05@gmail.com ↗",
                        SIGNAL,
                    ),
                ),
            ]
        )

        for filename, content in svg_outputs:
            target = assets_dir / filename
            _write_text_utf8(target, content)
            written_paths.append(target)

    readme_path = root_dir / "README.md"
    if readme_path.exists():
        readme_text = readme_path.read_text(encoding="utf-8")
        updated_readme = update_readme_cache_bust(
            readme_text,
            [p.name for p in written_paths],
            version_ts,
        )
        _write_text_utf8(readme_path, updated_readme)

    return written_paths


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate profile SVG cards and cache-bust README.md."
    )
    parser.add_argument(
        "--mode",
        choices=["all", "leaderboard"],
        default="all",
        help="Regenerate all 14 SVGs or only arcade-cabinet.svg (default: all).",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Skip GitHub API requests and use cached/local data only.",
    )
    parser.add_argument(
        "--ts",
        type=int,
        default=None,
        help="Unix timestamp for README ?v= cache busting (defaults to current time).",
    )
    parser.add_argument(
        "--arcade-url",
        default=None,
        help="Override playable arcade URL displayed inside generated SVGs.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root containing data/, assets/, and README.md.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    generate_all(
        root=args.root,
        mode=args.mode,
        offline=args.offline,
        ts=args.ts,
        arcade_url=args.arcade_url,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
