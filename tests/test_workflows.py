import re
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"
SYNC_WORKFLOW = WORKFLOWS_DIR / "sync-profile.yml"
LEADERBOARD_WORKFLOW = WORKFLOWS_DIR / "update-leaderboard.yml"
GITIGNORE_PATH = REPO_ROOT / ".gitignore"
ASSETS_DIR = REPO_ROOT / "assets"
README_PATH = REPO_ROOT / "README.md"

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


def test_gitignore_ignores_python_caches():
    assert GITIGNORE_PATH.exists(), ".gitignore is missing"
    content = GITIGNORE_PATH.read_text(encoding="utf-8")
    assert "__pycache__/" in content
    assert ".pytest_cache/" in content


def test_sync_profile_workflow_contract():
    assert SYNC_WORKFLOW.exists(), f"Missing {SYNC_WORKFLOW}"
    text = SYNC_WORKFLOW.read_text(encoding="utf-8")

    assert "schedule:" in text
    assert "0 */6 * * *" in text
    assert "workflow_dispatch:" in text
    assert "push:" in text
    assert "scripts/**" in text
    assert "data/projects.json" in text
    assert ".github/workflows/sync-profile.yml" in text

    assert re.search(r"permissions:\s*\n\s+contents:\s*write", text)
    assert re.search(r"uses:\s+actions/checkout@[0-9a-f]{40}", text)
    assert re.search(r"uses:\s+actions/setup-python@[0-9a-f]{40}", text)
    assert "timeout-minutes:" in text
    assert "concurrency:" in text
    assert "group: leaderboard-sync" in text
    assert "cancel-in-progress: false" in text
    assert "ref: main" in text
    assert "GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}" in text
    assert "PYTHONPATH: ." in text or 'PYTHONPATH: "."' in text
    assert "python scripts/generate_svgs.py --mode all" in text
    assert "assets/*.svg" in text
    assert "data/contributions_cache.json" in text
    assert "README.md" in text
    assert "git pull --rebase" in text
    assert "[skip ci]" in text


def test_update_leaderboard_workflow_contract_and_injection_safety():
    assert LEADERBOARD_WORKFLOW.exists(), f"Missing {LEADERBOARD_WORKFLOW}"
    text = LEADERBOARD_WORKFLOW.read_text(encoding="utf-8")

    assert "repository_dispatch:" in text
    assert "score-submitted" in text
    assert "concurrency:" in text
    assert "group: leaderboard-sync" in text
    assert "cancel-in-progress: false" in text
    assert "ref: main" in text
    assert re.search(r"uses:\s+actions/checkout@[0-9a-f]{40}", text)
    assert re.search(r"uses:\s+actions/setup-python@[0-9a-f]{40}", text)
    assert "timeout-minutes:" in text
    assert re.search(r"permissions:\s*\n\s+contents:\s*write", text)

    # Extract payload via env: and never interpolate client_payload directly inside run:
    for field in ("handle", "score", "maxCombo", "submittedAt"):
        assert f"github.event.client_payload.{field}" in text

    run_blocks = re.findall(
        r"run:\s*\|\n((?:[ \t]+.*\n?)*)",
        text,
    )
    assert run_blocks, "Expected multiline run blocks in update-leaderboard.yml"
    for block in run_blocks:
        assert "client_payload" not in block
        assert "${{" not in block

    assert "PYTHONPATH: ." in text or 'PYTHONPATH: "."' in text
    assert "python scripts/leaderboard.py" in text
    assert '--handle="$HANDLE"' in text
    assert '--score="$SCORE"' in text
    assert '--max-combo="$MAX_COMBO"' in text
    assert '--submitted-at="$SUBMITTED_AT"' in text
    assert "python scripts/generate_svgs.py --mode leaderboard" in text
    assert "data/leaderboard.json" in text
    assert "assets/arcade-cabinet.svg" in text
    assert "README.md" in text
    assert "git pull --rebase" in text
    assert "[skip ci]" in text


def test_assets_contain_all_14_valid_svgs_matching_readme():
    assert ASSETS_DIR.is_dir(), "assets/ directory is missing"
    svg_files = {p.name: p for p in ASSETS_DIR.glob("*.svg")}
    assert set(svg_files.keys()) == EXPECTED_ASSETS

    for name, path in svg_files.items():
        raw = path.read_text(encoding="utf-8")
        assert "<script" not in raw.lower(), f"Disallowed <script in {name}"
        root = ET.fromstring(raw)
        assert root.tag.endswith("svg"), f"{name} root is not <svg>"

    readme = README_PATH.read_text(encoding="utf-8")
    refs = re.findall(r"\./assets/([a-z0-9\-]+\.svg)(?:\?v=(\d+))?", readme)
    referenced_names = {name for name, _ in refs}
    assert referenced_names == EXPECTED_ASSETS
    for name, version in refs:
        assert version, f"README reference to {name} is missing ?v=<unix_ts> cache-buster"
