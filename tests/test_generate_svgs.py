import http.client
import io
import json
import re
import shutil
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from scripts.generate_svgs import generate_all, main, update_readme_cache_bust
from scripts.github_client import fetch_contribution_bars, fetch_project_stats

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_ASSETS = {
    "hero-banner.svg",
    "stage-apix.svg",
    "stage-apix-live.svg",
    "stage-essayai.svg",
    "stage-essayai-live.svg",
    "stage-mahasetu.svg",
    "stage-mahasetu-live.svg",
    "stage-nexusdesk.svg",
    "stage-nexusdesk-live.svg",
    "commit-horizon.svg",
    "arcade-cabinet.svg",
    "footer-portfolio.svg",
    "footer-linkedin.svg",
    "footer-email.svg",
}


def _copy_repo_inputs(dest: Path) -> None:
    shutil.copytree(REPO_ROOT / "data", dest / "data")
    shutil.copy2(REPO_ROOT / "README.md", dest / "README.md")


def test_cache_bust_rewrites_only_targeted_assets_idempotently():
    sample = (
        '<img src="./assets/arcade-cabinet.svg?v=100">'
        '<img src="./assets/hero-banner.svg">'
        '<img src="./assets/stage-apix.svg">'
        '<img src="./assets/stage-apix-live.svg?v=100">'
    )
    out = update_readme_cache_bust(sample, ["arcade-cabinet.svg", "stage-apix.svg"], 999)
    assert "./assets/arcade-cabinet.svg?v=999" in out
    assert "./assets/stage-apix.svg?v=999" in out
    assert "./assets/hero-banner.svg" in out
    assert "?v=999" not in out.split("hero-banner.svg")[1][:10]
    assert "./assets/stage-apix-live.svg?v=100" in out

    # Running a second time with the same version is completely idempotent
    out_twice = update_readme_cache_bust(out, ["arcade-cabinet.svg", "stage-apix.svg"], 999)
    assert out_twice == out


def test_generates_valid_escaped_svgs_offline(tmp_path: Path):
    _copy_repo_inputs(tmp_path)

    # Inject adversarial XML/XSS characters into leaderboard and projects
    board_path = tmp_path / "data" / "leaderboard.json"
    board = json.loads(board_path.read_text(encoding="utf-8"))
    board["entries"] = [
        {
            "handle": 'bad<script>"&user',
            "score": 1500,
            "maxCombo": 3,
            "achievedAt": "2026-12-03T00:00:00Z",
            "isCreatorBenchmark": True,
        }
    ]
    board_path.write_text(json.dumps(board, indent=2), encoding="utf-8")

    projects_path = tmp_path / "data" / "projects.json"
    projects = json.loads(projects_path.read_text(encoding="utf-8"))
    projects["projects"][0]["title"] = "APIx <2026> & Beyond"
    projects["projects"][0]["subtitle"] = 'Live "Quotes" & <script>alert(1)</script> Index'
    projects["projects"][0]["stackLabel"] = "PYTHON & RENDER <FAST>"
    projects_path.write_text(json.dumps(projects, indent=2), encoding="utf-8")

    written = generate_all(tmp_path, mode="all", offline=True, ts=1796284000)
    assert len(written) == 14
    assert {p.name for p in written} == EXPECTED_ASSETS

    for svg_path in written:
        text = svg_path.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "<script" not in lowered
        assert "@import" not in lowered
        assert ":hover" not in lowered
        assert "prefers-reduced-motion" in text
        assert not re.search(
            r"(?:^|[\s,{])(?:0%|from)\s*\{[^}]*(?:opacity|width)\s*:\s*0(?:\s*[;}]|$)",
            lowered,
        )
        ET.fromstring(text)  # Must parse cleanly as valid XML

    cabinet_svg = (tmp_path / "assets" / "arcade-cabinet.svg").read_text(encoding="utf-8")
    assert "CREATOR BENCHMARK" in cabinet_svg
    assert "OPEN CHALLENGER SLOT" in cabinet_svg
    assert "PLAY NOW" in cabinet_svg
    assert "bad&lt;script&gt;" in cabinet_svg

    apix_svg = (tmp_path / "assets" / "stage-apix.svg").read_text(encoding="utf-8")
    assert "APIx &lt;2026&gt; &amp; Beyond" in apix_svg

    readme_out = (tmp_path / "README.md").read_text(encoding="utf-8")
    for name in EXPECTED_ASSETS:
        assert f"./assets/{name}?v=1796284000" in readme_out


def test_mode_leaderboard_updates_only_arcade_cabinet_and_readme_target(tmp_path: Path):
    _copy_repo_inputs(tmp_path)
    generate_all(tmp_path, mode="all", offline=True, ts=1000)

    hero_path = tmp_path / "assets" / "hero-banner.svg"
    sentinel_before = hero_path.read_text(encoding="utf-8")
    hero_path.write_text(sentinel_before.replace("</svg>", "<!-- keep-me --></svg>"), encoding="utf-8")

    # Add a second challenger to leaderboard.json
    board_path = tmp_path / "data" / "leaderboard.json"
    board = json.loads(board_path.read_text(encoding="utf-8"))
    board["entries"].insert(
        0,
        {
            "handle": "cyber_ace",
            "score": 2850,
            "maxCombo": 5,
            "achievedAt": "2026-12-03T06:00:00Z",
        },
    )
    board_path.write_text(json.dumps(board, indent=2), encoding="utf-8")

    exit_code = main(["--mode", "leaderboard", "--ts", "2000", "--root", str(tmp_path)])
    assert exit_code == 0

    # Other SVGs untouched
    assert "<!-- keep-me -->" in hero_path.read_text(encoding="utf-8")

    # Arcade cabinet regenerated with new leader
    cabinet_text = (tmp_path / "assets" / "arcade-cabinet.svg").read_text(encoding="utf-8")
    ET.fromstring(cabinet_text)
    assert "cyber_ace" in cabinet_text
    assert "2,850" in cabinet_text
    assert "CREATOR BENCHMARK" in cabinet_text

    # Only arcade-cabinet.svg?v= bumped to 2000; others stay at 1000
    readme_out = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "./assets/arcade-cabinet.svg?v=2000" in readme_out
    for name in EXPECTED_ASSETS - {"arcade-cabinet.svg"}:
        assert f"./assets/{name}?v=1000" in readme_out


def test_online_api_error_falls_back_to_cache_and_project_defaults(tmp_path: Path, monkeypatch):
    _copy_repo_inputs(tmp_path)
    original_cache = (tmp_path / "data" / "contributions_cache.json").read_text(encoding="utf-8")

    def broken_urlopen(*args, **kwargs):
        raise urllib.error.URLError("simulated network failure")

    monkeypatch.setattr(urllib.request, "urlopen", broken_urlopen)
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_simulated_token")

    assert fetch_project_stats("skillnest05", "ApiX", "ghp_simulated_token") is None
    assert fetch_contribution_bars("skillnest05", "ghp_simulated_token") is None

    written = generate_all(tmp_path, mode="all", offline=False, ts=1796284555)
    assert len(written) == 14
    for svg_path in written:
        ET.fromstring(svg_path.read_text(encoding="utf-8"))

    # Cache should remain intact when live GraphQL fails
    assert (tmp_path / "data" / "contributions_cache.json").read_text(encoding="utf-8") == original_cache


def test_online_fetch_success_renders_live_stats_and_updates_cache(tmp_path: Path, monkeypatch):
    _copy_repo_inputs(tmp_path)

    class _FakeResponse:
        def __init__(self, payload: dict):
            self._buf = io.BytesIO(json.dumps(payload).encode("utf-8"))

        def read(self) -> bytes:
            return self._buf.read()

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    def fake_urlopen(req, timeout=8):
        url = req.full_url if hasattr(req, "full_url") else str(req)
        if url.endswith("/graphql"):
            weeks = [
                {"contributionDays": [{"contributionCount": (idx % 5) + 1} for _ in range(7)]}
                for idx in range(36)
            ]
            return _FakeResponse(
                {
                    "data": {
                        "user": {
                            "contributionsCollection": {
                                "contributionCalendar": {"weeks": weeks}
                            }
                        }
                    }
                }
            )
        return _FakeResponse(
            {
                "stargazers_count": 42,
                "forks_count": 7,
                "language": "Python",
                "pushed_at": "2026-12-02T18:30:00Z",
            }
        )

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_live_test")

    stats = fetch_project_stats("skillnest05", "ApiX", "ghp_live_test")
    assert stats is not None
    assert stats["stargazers_count"] == 42
    assert stats["language"] == "Python"

    bars = fetch_contribution_bars("skillnest05", "ghp_live_test", count=32)
    assert bars is not None and len(bars) == 32
    assert all(isinstance(v, int) and v >= 0 for v in bars)

    written = generate_all(tmp_path, mode="all", offline=False, ts=1796285000)
    assert len(written) == 14
    apix_svg = (tmp_path / "assets" / "stage-apix.svg").read_text(encoding="utf-8")
    assert "42" in apix_svg
    assert "2026-12-02" in apix_svg

    updated_cache = json.loads((tmp_path / "data" / "contributions_cache.json").read_text(encoding="utf-8"))
    assert updated_cache["bars"] == bars


def test_leaderboard_cabinet_handles_empty_and_full_top5_plus_arcade_url_override(tmp_path: Path):
    _copy_repo_inputs(tmp_path)
    board_path = tmp_path / "data" / "leaderboard.json"

    # Case 1: Empty leaderboard renders 5 open slots cleanly
    board_path.write_text(json.dumps({"updatedAt": "2026-12-03T00:00:00Z", "entries": []}), encoding="utf-8")
    generate_all(tmp_path, mode="leaderboard", offline=True, ts=3000, arcade_url="https://custom.arcade.dev")
    empty_svg = (tmp_path / "assets" / "arcade-cabinet.svg").read_text(encoding="utf-8")
    ET.fromstring(empty_svg)
    assert empty_svg.count("OPEN CHALLENGER SLOT") == 5
    assert "custom.arcade.dev" in empty_svg
    assert "CREATOR BENCHMARK" not in empty_svg

    # Case 2: 7 entries renders only top 5 and zero open slots
    entries = [
        {"handle": f"runner_{i}", "score": 5000 - i * 300, "maxCombo": 5, "achievedAt": "2026-12-03T00:00:00Z"}
        for i in range(7)
    ]
    board_path.write_text(json.dumps({"updatedAt": "2026-12-03T00:00:00Z", "entries": entries}), encoding="utf-8")
    generate_all(tmp_path, mode="leaderboard", offline=True, ts=3001)
    full_svg = (tmp_path / "assets" / "arcade-cabinet.svg").read_text(encoding="utf-8")
    ET.fromstring(full_svg)
    assert "OPEN CHALLENGER SLOT" not in full_svg
    assert "@runner_0" in full_svg
    assert "@runner_4" in full_svg
    assert "@runner_5" not in full_svg


def test_github_client_handles_malformed_json_and_graphql_errors(monkeypatch):
    class _RawResponse:
        def __init__(self, text: str):
            self._buf = io.BytesIO(text.encode("utf-8"))

        def read(self) -> bytes:
            return self._buf.read()

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout=8: _RawResponse("{not-json"))
    assert fetch_project_stats("skillnest05", "ApiX", None) is None
    assert fetch_contribution_bars("skillnest05", "tok") is None

    monkeypatch.setattr(
        urllib.request,
        "urlopen",
        lambda req, timeout=8: _RawResponse(json.dumps({"errors": [{"message": "rate limit"}], "data": {"user": None}})),
    )
    assert fetch_contribution_bars("skillnest05", "tok") is None
    assert fetch_contribution_bars("skillnest05", None) is None


def test_github_client_handles_http_incomplete_read(tmp_path: Path, monkeypatch):
    _copy_repo_inputs(tmp_path)

    def incomplete_urlopen(*args, **kwargs):
        raise http.client.IncompleteRead(b'{"partial": ')

    monkeypatch.setattr(urllib.request, "urlopen", incomplete_urlopen)
    monkeypatch.setenv("GITHUB_TOKEN", "ghp_simulated_token")

    assert fetch_project_stats("skillnest05", "ApiX", "ghp_simulated_token") is None
    assert fetch_contribution_bars("skillnest05", "ghp_simulated_token") is None

    written = generate_all(tmp_path, mode="all", offline=False, ts=1796284999)
    assert len(written) == 14
    for svg_path in written:
        ET.fromstring(svg_path.read_text(encoding="utf-8"))


def test_github_client_and_svg_url_guards_reject_unsafe_inputs(monkeypatch):
    from scripts.svg_builders import _extract_host

    assert _extract_host("javascript:alert(1)") == ""
    assert _extract_host("data:text/html,<script>") == ""
    assert _extract_host("https://skillnest-arcade.vercel.app/play") == "skillnest-arcade.vercel.app"

    called = False

    def fail_if_called(*args, **kwargs):
        nonlocal called
        called = True
        raise AssertionError("urlopen should not be called for invalid segments")

    monkeypatch.setattr(urllib.request, "urlopen", fail_if_called)
    assert fetch_project_stats("../bad", "repo", None) is None
    assert fetch_project_stats("owner", "repo/evil", None) is None
    assert called is False


